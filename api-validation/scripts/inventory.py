#!/usr/bin/env python3
"""Build ledger/operations.csv and ledger/tags.csv from the spec in reference/.

Usage: python3 scripts/inventory.py [path/to/spec]

Safe to re-run when the client sends a new spec: tag codes are kept, and
changed operations get a new spec_hash, which makes their cases show up in
`status.py --todo` without anyone re-reading the spec.
"""

import json
import sys

from lib.common import (CONTRACTS, HTTP_METHODS, index, iter_operations, load_spec, log_run, op_hash,
                        op_id_for, read_ledger, rel, resolve, slug, write_ledger)
from lib.webhook import load_config


def make_code(tag, used):
    words = [w for w in slug(tag).split("-") if w] or ["misc"]
    base = "".join(w[:3] for w in words[:2]).upper() if len(words) > 1 else words[0][:4].upper()
    code, n = base, 2
    while code in used:
        code, n = f"{base}{n}", n + 1
    return code


def spec_events(spec):
    """Webhook payloads the spec documents: OpenAPI 3.1 `webhooks` and operation `callbacks`."""
    found = {}

    def add(name, path_item, where):
        for method in HTTP_METHODS:
            op = (path_item or {}).get(method)
            if not isinstance(op, dict):
                continue
            media = ((op.get("requestBody") or {}).get("content") or {}).get("application/json")
            if media and media.get("schema"):
                found[name] = (resolve(spec, media["schema"]), where, op.get("summary") or op.get("description") or "")

    for name, item in (spec.get("webhooks") or {}).items():
        add(name, resolve(spec, item), f"webhooks.{name}")
    for path, method, op, _ in iter_operations(spec):
        for cb_name, cb in (op.get("callbacks") or {}).items():
            for expr, item in (resolve(spec, cb) or {}).items():
                add(cb_name, resolve(spec, item), f"{method.upper()} {path} callbacks.{cb_name}")
    return found


def sync_events(spec):
    type_path = load_config()["event"]["type_path"].split(".")[-1]
    events = index(read_ledger("events"), "event_type")
    added = 0
    for name, (schema, where, summary) in spec_events(spec).items():
        type_schema = (schema.get("properties") or {}).get(type_path) or {}
        values = type_schema.get("enum") or ([type_schema["const"]] if "const" in type_schema else [])
        event_type = values[0] if len(values) == 1 else name
        path = CONTRACTS / f"{event_type}.schema.json"
        existing = json.loads(path.read_text()) if path.exists() else None
        if existing is None or existing.get("x-source") == "spec":
            CONTRACTS.mkdir(parents=True, exist_ok=True)
            contract = {"$schema": "https://json-schema.org/draft/2020-12/schema", "title": event_type,
                        "description": summary, "x-source": "spec", "x-spec-ref": where, **schema}
            path.write_text(json.dumps(contract, indent=2, default=str) + "\n", encoding="utf-8")
        if event_type not in events:
            events[event_type] = {"event_type": event_type, "source": "spec", "status": "not-tested",
                                  "contract": rel(path)}
            added += 1
    write_ledger("events", sorted(events.values(), key=lambda e: e["event_type"]))
    return len(events), added


def main():
    spec, path = load_spec(sys.argv[1] if len(sys.argv) > 1 else None)
    old_ops = index(read_ledger("operations"), "op_id")
    tags = index(read_ledger("tags"), "tag")
    used = {t["tag_code"] for t in tags.values()}

    rows, seen = [], set()
    for p, method, op, shared in iter_operations(spec):
        tag = (op.get("tags") or ["untagged"])[0]
        if tag not in tags:
            code = make_code(tag, used)
            used.add(code)
            tags[tag] = {"tag": tag, "tag_code": code, "folder": f"{code}-{slug(tag)}"}
        op_id = op_id_for(p, method, op)
        if op_id in seen:
            print(f"warning: duplicate operation id {op_id!r}; add operationId values to the spec copy")
        seen.add(op_id)
        rows.append({
            "op_id": op_id, "method": method.upper(), "path": p, "tag": tag,
            "tag_code": tags[tag]["tag_code"], "summary": (op.get("summary") or "").strip(),
            "spec_hash": op_hash(spec, op, shared),
        })

    write_ledger("operations", rows)
    write_ledger("tags", sorted(tags.values(), key=lambda t: t["tag_code"]))

    new = [r for r in rows if r["op_id"] not in old_ops]
    changed = [r for r in rows if r["op_id"] in old_ops and old_ops[r["op_id"]]["spec_hash"] != r["spec_hash"]]
    removed = sorted(set(old_ops) - seen)
    print(f"{rel(path)}: {len(rows)} operations in {len({r['tag'] for r in rows})} tags "
          f"({len(new)} new, {len(changed)} changed, {len(removed)} removed)")
    for label, items in (("changed", [r["op_id"] for r in changed]), ("removed", removed)):
        if items and old_ops:
            print(f"  {label}: " + ", ".join(items[:15]) + (" ..." if len(items) > 15 else ""))
    if old_ops and (new or changed or removed):
        cases = read_ledger("cases")
        changed_ids = {r["op_id"] for r in changed}
        stale = [c["case_id"] for c in cases if c["op_id"] in changed_ids and c["status"] == "pass"]
        orphans = [c["case_id"] for c in cases if c["op_id"] in set(removed)]
        if stale:
            print(f"{len(stale)} passing cases are now stale (their operation changed): scripts/run.sh todo")
        if orphans:
            print(f"cases on removed operations, decide whether to delete them: {', '.join(orphans[:10])}")
        if new:
            print(f"new operations without cases: {', '.join(r['op_id'] for r in new[:10])}")
        log_run("spec", rel(path), f"{len(new)} new, {len(changed)} changed, {len(removed)} removed operations"
                + (f"; {len(stale)} case{'s' if len(stale) != 1 else ''} to re-run" if stale else ""))
    total, added = sync_events(spec)
    if total:
        print(f"webhook events: {total} in ledger/events.csv ({added} new from the spec)")
    else:
        print("webhook events: none in the spec (if the API sends webhooks, get the event list from the client docs)")


if __name__ == "__main__":
    main()
