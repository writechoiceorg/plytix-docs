#!/usr/bin/env python3
"""Work with captured webhooks and their contracts. Short output by design.

Usage:
  python3 scripts/webhooks.py list [--type T]                 captured events (newest last)
  python3 scripts/webhooks.py show <n>                        one event in full
  python3 scripts/webhooks.py validate <n> [--type T] [--match path=value ...]
  python3 scripts/webhooks.py draft <type> [--from <n>]       draft a contract from a captured event
  python3 scripts/webhooks.py contracts                       contracts, their source, and what was seen
  python3 scripts/webhooks.py send <type> [--data JSON] [--to URL]   simulate a provider (signed if configured)
  python3 scripts/webhooks.py selftest [--to URL]             round trip + validation of a signed test event

Contracts live in webhooks/contracts/<type>.schema.json. Their "x-source" says
where they come from: spec | docs | observed. Observed contracts are drafts:
they only prove the payload matches itself, so they are flagged until someone
confirms them against the client's docs.
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.webhook import (CONTRACTS, ROOT, contract_path, draft_schema, get_path, load_config,  # noqa: E402
                         schema_paths, sign, validate_event)

STORE = ROOT / "results" / "webhooks" / "events.jsonl"


def load_env():
    env = ROOT / "collection" / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def stored():
    if not STORE.exists():
        return []
    return [json.loads(line) for line in STORE.read_text(encoding="utf-8").splitlines() if line.strip()]


def type_of(event, cfg):
    body = event.get("body")
    return get_path(body, cfg["event"]["type_path"]) if isinstance(body, dict) else None


def print_validation(result):
    print(f"{'OK' if result['ok'] else 'FAILED'}  type={result['type']}")
    for c in result["checks"]:
        print(f"  {c['status']:<7} {c['check']}: {c['detail']}")


def cmd_list(args, cfg):
    events = [e for e in stored() if not args.type or type_of(e, cfg) == args.type]
    for e in events[-30:]:
        when = time.strftime("%H:%M:%S", time.localtime(e["received_ms"] / 1000))
        print(f"#{e['n']:<4} {when}  {type_of(e, cfg) or 'unknown':<32} id={get_path(e.get('body'), cfg['event']['id_path'])}")
    print(f"{len(events)} events" + (f" (showing last 30)" if len(events) > 30 else ""))


def find(n):
    event = next((e for e in stored() if e["n"] == n), None)
    if not event:
        sys.exit(f"no captured event #{n} (python3 scripts/webhooks.py list)")
    return event


def cmd_show(args, cfg):
    event = find(args.n)
    print(json.dumps({k: v for k, v in event.items() if k != "raw"}, indent=2, ensure_ascii=False))


def cmd_validate(args, cfg):
    load_env()
    event = find(args.n)
    matches = dict(m.split("=", 1) for m in args.match or [])
    result = validate_event(event, args.type or type_of(event, cfg), matches, stored(), cfg)
    print_validation(result)
    sys.exit(0 if result["ok"] else 1)


def cmd_draft(args, cfg):
    path = contract_path(args.type)
    if path.exists() and json.loads(path.read_text()).get("x-source") in ("spec", "docs"):
        sys.exit(f"{path.relative_to(ROOT)} comes from the {json.loads(path.read_text())['x-source']}; not overwriting it")
    events = [e for e in stored() if type_of(e, cfg) == args.type]
    if args.source_n:
        events = [find(args.source_n)]
    if not events:
        sys.exit(f"no captured {args.type} event to draft from")
    schema = draft_schema(events[-1]["body"])
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "title": args.type,
              "x-source": "observed", "x-observed-from": f"event #{events[-1]['n']}", **schema}
    CONTRACTS.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(schema, indent=2) + "\n", encoding="utf-8")
    print(f"drafted {path.relative_to(ROOT)} from event #{events[-1]['n']} (x-source: observed)")
    print("next: compare it with the client's docs, add descriptions, tighten types/enums, set x-source to docs")


def cmd_contracts(args, cfg):
    events = stored()
    seen = {}
    for e in events:
        seen.setdefault(type_of(e, cfg), 0)
        seen[type_of(e, cfg)] += 1
    for path in sorted(CONTRACTS.glob("*.schema.json")):
        c = json.loads(path.read_text(encoding="utf-8"))
        name = path.name.replace(".schema.json", "")
        print(f"{name:<36} source={c.get('x-source', '?'):<9} fields={len(schema_paths(c)):<4} captured={seen.pop(name, 0)}")
    for name, n in seen.items():
        if name:
            print(f"{name:<36} NO CONTRACT          captured={n}")


def post(url, raw, headers):
    req = urllib.request.Request(url, data=raw.encode(), method="POST",
                                 headers={"content-type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.status


def build_event(event_type, data):
    return {"id": f"evt_{uuid.uuid4().hex[:16]}", "type": event_type,
            "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "data": data}


def signed_headers(raw, cfg):
    sig = cfg.get("signature") or {}
    secret = os.environ.get(sig.get("secret_env", "WEBHOOK_SECRET"), "")
    if not (sig.get("enabled") and secret):
        return {}
    value, ts = sign(raw, cfg, secret)
    headers = {sig["header"]: value}
    if sig.get("timestamp_header"):
        headers[sig["timestamp_header"]] = ts
    return headers


def cmd_send(args, cfg):
    load_env()
    port = os.environ.get("WEBHOOK_PORT", "3001")
    body = build_event(args.type, json.loads(args.data) if args.data else {"id": "sim_1"})
    raw = json.dumps(body, indent=2 if args.pretty else None)
    status = post(args.to or f"http://localhost:{port}/webhook", raw, signed_headers(raw, cfg))
    print(f"sent {args.type} {body['id']} -> {status}")


def cmd_selftest(args, cfg):
    load_env()
    port = os.environ.get("WEBHOOK_PORT", "3001")
    marker = uuid.uuid4().hex[:12]
    since = int(time.time() * 1000)
    body = build_event("webhook.selftest", {"marker": marker})
    raw = json.dumps(body)
    try:
        post(args.to or f"http://localhost:{port}/webhook", raw, signed_headers(raw, cfg))
    except urllib.error.URLError as exc:
        sys.exit(f"could not send to {args.to}: {exc}")
    url = (f"http://localhost:{port}/events/wait?type=webhook.selftest&match=data.marker={marker}"
           f"&since={since}&timeout=20")
    try:
        with urllib.request.urlopen(url, timeout=25) as resp:
            result = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        print(json.dumps(json.loads(exc.read()), indent=2))
        sys.exit("round trip FAILED: the test event never reached the capture server")
    v = result["validation"]
    sig = next(c for c in v["checks"] if c["check"] == "signature")
    print(f"round trip OK in {v['latency_ms']} ms via {args.to or 'localhost'}; signature: {sig['status']} ({sig['detail']})")
    sys.exit(0 if sig["status"] != "fail" else 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list")
    p.add_argument("--type")
    p = sub.add_parser("show")
    p.add_argument("n", type=int)
    p = sub.add_parser("validate")
    p.add_argument("n", type=int)
    p.add_argument("--type")
    p.add_argument("--match", action="append")
    p = sub.add_parser("draft")
    p.add_argument("type")
    p.add_argument("--from", dest="source_n", type=int)
    sub.add_parser("contracts")
    p = sub.add_parser("send")
    p.add_argument("type")
    p.add_argument("--data")
    p.add_argument("--to")
    p.add_argument("--pretty", action="store_true")
    p = sub.add_parser("selftest")
    p.add_argument("--to")
    args = ap.parse_args()
    cfg = load_config()
    {"list": cmd_list, "show": cmd_show, "validate": cmd_validate, "draft": cmd_draft, "contracts": cmd_contracts,
     "send": cmd_send, "selftest": cmd_selftest}[args.cmd](args, cfg)


if __name__ == "__main__":
    main()
