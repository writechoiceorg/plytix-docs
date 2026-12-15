"""Webhook validation: contracts (JSON Schema), undocumented fields, signatures, correlation.

Standard library only, so the capture server runs anywhere Python 3 does.
The schema checker covers the JSON Schema keywords API specs use in practice
(type, required, properties, additionalProperties, items, enum, const, pattern,
format, min/max, oneOf/anyOf/allOf, nullable, local $ref).
"""

import base64
import hashlib
import hmac
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:  # the server must still start without PyYAML; config then uses defaults
    yaml = None

ROOT = Path(__file__).resolve().parents[2]
WEBHOOKS = ROOT / "webhooks"
CONTRACTS = WEBHOOKS / "contracts"
CONFIG_FILE = WEBHOOKS / "config.yml"

DEFAULT_CONFIG = {
    "event": {"type_path": "type", "id_path": "id"},
    "signature": {"enabled": False},
}


def load_config():
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if yaml and CONFIG_FILE.exists():
        data = yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8")) or {}
        for key, value in data.items():
            if isinstance(value, dict) and isinstance(cfg.get(key), dict):
                cfg[key].update(value)
            else:
                cfg[key] = value
    return cfg


def contract_path(event_type):
    return CONTRACTS / f"{event_type}.schema.json"


def load_contract(event_type):
    path = contract_path(event_type)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def get_path(data, path):
    """Dot path lookup: 'data.object.id', list indexes allowed ('items.0.id')."""
    current = data
    for part in str(path).split("."):
        if part == "":
            continue
        if isinstance(current, dict) and part in current:
            current = current[part]
        elif isinstance(current, list) and part.isdigit() and int(part) < len(current):
            current = current[int(part)]
        else:
            return None
    return current


# ---------- schema ----------

FORMATS = {
    "date-time": lambda v: _is_datetime(v),
    "date": lambda v: bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", v)),
    "email": lambda v: bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", v)),
    "uri": lambda v: bool(re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", v)),
    "uuid": lambda v: bool(re.fullmatch(r"[0-9a-fA-F-]{36}", v)),
}


def _is_datetime(value):
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def _type_ok(value, kind):
    return {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
        "null": value is None,
    }.get(kind, True)


def _deref(schema, root, depth=0):
    while isinstance(schema, dict) and "$ref" in schema and depth < 20:
        ref = schema["$ref"]
        if not ref.startswith("#/"):
            return {}
        target = root
        for part in ref[2:].split("/"):
            target = target.get(part, {}) if isinstance(target, dict) else {}
        schema, depth = target, depth + 1
    return schema


def validate_schema(value, schema, root=None, path="$"):
    """Return (errors, undocumented). Undocumented = keys the contract doesn't describe."""
    root = root if root is not None else schema
    schema = _deref(schema, root)
    errors, undocumented = [], []
    if not isinstance(schema, dict) or not schema:
        return errors, undocumented

    if value is None and schema.get("nullable"):
        return errors, undocumented
    kinds = schema.get("type")
    if kinds:
        kinds = kinds if isinstance(kinds, list) else [kinds]
        if not any(_type_ok(value, k) for k in kinds):
            return [f"{path}: expected {'/'.join(kinds)}, got {type(value).__name__}"], undocumented
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: expected {schema['const']!r}, got {value!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not in {schema['enum']}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")
        fmt = FORMATS.get(schema.get("format"))
        if fmt and not fmt(value):
            errors.append(f"{path}: {value!r} is not a valid {schema['format']}")
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", 10**9):
            errors.append(f"{path}: length {len(value)} outside the allowed range")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: {value} < minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: {value} > maximum {schema['maximum']}")

    for sub in schema.get("allOf", []):
        e, u = validate_schema(value, sub, root, path)
        errors += e
    for combo in ("oneOf", "anyOf"):
        if schema.get(combo):
            results = [validate_schema(value, sub, root, path) for sub in schema[combo]]
            passing = [r for r in results if not r[0]]
            if not passing:
                best = min(results, key=lambda r: len(r[0]))
                errors.append(f"{path}: matches none of the {combo} options ({best[0][0] if best[0] else ''})")
            elif combo == "oneOf" and len(passing) > 1 and not any(_deref(s, root).get("discriminator") for s in schema[combo]):
                pass  # loose oneOf in API specs is common; don't fail on ambiguity

    if isinstance(value, dict):
        props = dict(schema.get("properties") or {})
        for sub in schema.get("allOf", []):
            props.update((_deref(sub, root) or {}).get("properties") or {})
        for name in schema.get("required", []):
            if name not in value:
                errors.append(f"{path}.{name}: required field missing")
        additional = schema.get("additionalProperties", True)
        has_combo = any(schema.get(k) for k in ("oneOf", "anyOf"))
        for key, item in value.items():
            if key in props:
                e, u = validate_schema(item, props[key], root, f"{path}.{key}")
                errors += e
                undocumented += u
            elif additional is False:
                errors.append(f"{path}.{key}: not allowed by the contract")
            elif isinstance(additional, dict) and additional:
                e, u = validate_schema(item, additional, root, f"{path}.{key}")
                errors += e
                undocumented += u
            elif props and not has_combo:
                undocumented.append(f"{path}.{key}")
    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for i, item in enumerate(value[:50]):
            e, u = validate_schema(item, schema["items"], root, f"{path}[{i}]")
            errors += e
            undocumented += [x for x in u if x not in undocumented]
    return errors, sorted(set(undocumented))


def field_paths(value, prefix="$"):
    """Every field path present in a payload, lists collapsed to [] (for documented-vs-seen diffs)."""
    paths = set()
    if isinstance(value, dict):
        for k, v in value.items():
            p = f"{prefix}.{k}"
            paths.add(p)
            paths |= field_paths(v, p)
    elif isinstance(value, list):
        for v in value[:20]:
            paths |= field_paths(v, f"{prefix}[]")
    return paths


def schema_paths(schema, root=None, prefix="$", depth=0):
    """Every field path a contract documents, with whether it is required."""
    root = root if root is not None else schema
    schema = _deref(schema, root)
    out = {}
    if not isinstance(schema, dict) or depth > 8:
        return out
    for sub in schema.get("allOf", []) + schema.get("oneOf", []) + schema.get("anyOf", []):
        out.update(schema_paths(sub, root, prefix, depth + 1))
    required = set(schema.get("required", []))
    for name, sub in (schema.get("properties") or {}).items():
        p = f"{prefix}.{name}"
        sub_d = _deref(sub, root)
        out[p] = {"required": name in required, "type": _describe_type(sub_d),
                  "description": (sub_d or {}).get("description", "")}
        out.update(schema_paths(sub_d, root, p, depth + 1))
    items = schema.get("items")
    if isinstance(items, dict):
        out.update(schema_paths(items, root, f"{prefix}[]", depth + 1))
    return out


def _describe_type(schema):
    if not isinstance(schema, dict):
        return ""
    kind = schema.get("type", "")
    kind = "/".join(kind) if isinstance(kind, list) else kind
    if schema.get("enum"):
        kind += " (" + ", ".join(map(str, schema["enum"][:6])) + ")"
    elif schema.get("format"):
        kind += f" ({schema['format']})"
    return kind.strip()


def draft_schema(value):
    """Draft a contract from an observed payload. Marked as observed: it proves nothing on its own."""
    if isinstance(value, dict):
        return {"type": "object", "required": sorted(value),
                "properties": {k: draft_schema(v) for k, v in value.items()}}
    if isinstance(value, list):
        return {"type": "array", "items": draft_schema(value[0]) if value else {}}
    if isinstance(value, bool):
        return {"type": "boolean"}
    if isinstance(value, int):
        return {"type": "integer"}
    if isinstance(value, float):
        return {"type": "number"}
    if value is None:
        return {"nullable": True}
    out = {"type": "string"}
    if isinstance(value, str) and _is_datetime(value) and re.match(r"\d{4}-\d{2}-\d{2}T", value):
        out["format"] = "date-time"
    return out


# ---------- signature ----------

def _template_regex(template):
    """'t={timestamp},v1={signature}' -> regex with named groups."""
    if template.strip() == "{signature}":
        return re.compile(r"(?P<signature>.+)")  # whole header, may hold several "v1,<sig>" entries
    parts = re.split(r"(\{[a-z_]+\})", template)
    pattern = ""
    for part in parts:
        m = re.fullmatch(r"\{([a-z_]+)\}", part)
        pattern += f"(?P<{m.group(1)}>[^,; ]+)" if m else re.escape(part)
    return re.compile(pattern)


def verify_signature(event, cfg, secret=None):
    """Return (status, detail): status is pass | fail | warn | skipped."""
    sig = cfg.get("signature") or {}
    if not sig.get("enabled"):
        return "skipped", "signature checking is off in webhooks/config.yml"
    secret = secret if secret is not None else os.environ.get(sig.get("secret_env", "WEBHOOK_SECRET"), "")
    if not secret:
        return "skipped", f"no secret: set {sig.get('secret_env', 'WEBHOOK_SECRET')} in collection/.env"
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    header_value = headers.get(sig.get("header", "").lower())
    if header_value is None:
        return "fail", f"header {sig.get('header')!r} missing"
    m = _template_regex(sig.get("format", "{signature}")).search(header_value)
    if not m:
        return "fail", f"header {sig.get('header')!r} does not match format {sig.get('format')!r}"
    values = m.groupdict()
    if "timestamp_header" in sig:
        values["timestamp"] = headers.get(sig["timestamp_header"].lower(), "")
    values["body"] = event.get("raw", "")
    try:
        payload = sig.get("signed_payload", "{body}").format_map(
            {**values, **{f"header_{k.replace('-', '_')}": v for k, v in headers.items()}})
    except KeyError as missing:
        return "fail", f"signed_payload uses {missing} which is not available"
    if sig.get("secret_encoding") == "base64":
        key = base64.b64decode(secret.split("_", 1)[1] if secret.startswith("whsec_") else secret)
    else:
        key = secret.encode()
    digest = hmac.new(key, payload.encode(), getattr(hashlib, sig.get("algorithm", "sha256"))).digest()
    expected = base64.b64encode(digest).decode() if sig.get("encoding") == "base64" else digest.hex()
    received = [s for s in re.split(r"[ ,]", values.get("signature", "")) if s]
    if not any(hmac.compare_digest(expected, r.split(",")[-1]) for r in received):
        if event.get("via") == "smee":
            # smee.io forwards a re-serialized body, never the original bytes. Try the compact form
            # most providers send; if that fails too, the check can't be judged through this relay.
            compact = json.dumps(event.get("body"), separators=(",", ":"), ensure_ascii=False)
            if compact != event.get("raw") and verify_signature({**event, "raw": compact, "via": "checked"}, cfg, secret)[0] == "pass":
                return "pass", "verified on smee's re-serialized body (for a byte-exact check use WEBHOOK_RELAY=cloudflared)"
            return "warn", ("can't verify through smee: it re-serializes the body. "
                            "Run once with WEBHOOK_RELAY=cloudflared (or none) to prove signatures")
        return "fail", "signature does not match: wrong secret, or the signing scheme in webhooks/config.yml is not the provider's"
    tolerance = sig.get("tolerance_seconds")
    ts = values.get("timestamp")
    if tolerance and ts and ts.isdigit():
        stamp = int(ts) / (1000 if len(ts) > 11 else 1)
        if abs(time.time() - stamp) > tolerance:
            return "fail", f"timestamp outside the {tolerance}s tolerance (replay protection)"
    return "pass", f"{sig.get('algorithm', 'sha256')} HMAC verified"


def sign(raw_body, cfg, secret, timestamp=None):
    """Produce the signature header for a body, for the local simulator and self-tests."""
    sig = cfg["signature"]
    timestamp = str(timestamp or int(time.time()))
    payload = sig.get("signed_payload", "{body}").format_map({"body": raw_body, "timestamp": timestamp,
                                                              "id": "evt_sim"})
    key = base64.b64decode(secret.split("_", 1)[1] if secret.startswith("whsec_") else secret) \
        if sig.get("secret_encoding") == "base64" else secret.encode()
    digest = hmac.new(key, payload.encode(), getattr(hashlib, sig.get("algorithm", "sha256"))).digest()
    value = base64.b64encode(digest).decode() if sig.get("encoding") == "base64" else digest.hex()
    return sig.get("format", "{signature}").replace("{timestamp}", timestamp).replace("{signature}", value), timestamp


# ---------- full validation ----------

def validate_event(event, expected_type=None, matches=None, all_events=(), cfg=None, since_ms=None):
    """Validate one captured event. Returns a dict the Bruno wait step asserts on."""
    cfg = cfg or load_config()
    body = event.get("body")
    checks = []

    def add(name, status, detail=""):
        checks.append({"check": name, "status": status, "detail": detail})

    actual_type = get_path(body, cfg["event"]["type_path"]) if isinstance(body, (dict, list)) else None
    if not isinstance(body, (dict, list)):
        add("json", "fail", "body is not JSON")
    if expected_type:
        add("type", "pass" if actual_type == expected_type else "fail",
            f"expected {expected_type!r}, got {actual_type!r}")
    for path, want in (matches or {}).items():
        got = get_path(body, path)
        add(f"match {path}", "pass" if str(got) == str(want) else "fail", f"expected {want!r}, got {got!r}")

    undocumented = []
    contract = load_contract(actual_type or expected_type or "")
    if contract is None:
        add("contract", "fail", f"no contract webhooks/contracts/{actual_type or expected_type}.schema.json "
                                "(from the spec, the client docs, or `webhooks.py draft`)")
    else:
        errors, undocumented = validate_schema(body, contract)
        source = contract.get("x-source", "unknown")
        add("contract", "fail" if errors else "pass",
            "; ".join(errors[:8]) + (f" (+{len(errors) - 8} more)" if len(errors) > 8 else "") if errors
            else f"matches the {source} contract")
        if undocumented:
            add("undocumented fields", "warn", ", ".join(undocumented[:15]))
        if source == "observed":
            add("contract source", "warn", "contract drafted from a captured payload, not confirmed by the spec or docs")

    status, detail = verify_signature(event, cfg)
    add("signature", status, detail)

    event_id = get_path(body, cfg["event"]["id_path"]) if isinstance(body, dict) else None
    if event_id is not None:
        copies = sum(1 for e in all_events if isinstance(e.get("body"), dict)
                     and get_path(e["body"], cfg["event"]["id_path"]) == event_id)
        add("delivered once", "pass" if copies <= 1 else "warn", f"event id {event_id} received {copies} times")

    latency = event["received_ms"] - since_ms if since_ms else None
    if latency is not None:
        add("latency", "pass", f"{latency} ms after the trigger")

    return {
        "ok": not any(c["status"] == "fail" for c in checks),
        "type": actual_type,
        "checks": checks,
        "warnings": [f"{c['check']}: {c['detail']}" for c in checks if c["status"] == "warn"],
        "failures": [f"{c['check']}: {c['detail']}" for c in checks if c["status"] == "fail"],
        "undocumented": undocumented,
        "latency_ms": latency,
    }
