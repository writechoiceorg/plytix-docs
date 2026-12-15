#!/usr/bin/env python3
"""Create Bruno request files and their ledger rows from the spec, so Claude only fills in judgment.

Usage:
  python3 scripts/scaffold.py case <op_id> [--categories happy,auth,...] [--title "..."]
  python3 scripts/scaffold.py case <op_id> --categories required --what "name missing"
  python3 scripts/scaffold.py flow UC-001
  python3 scripts/scaffold.py step UC-001 <op_id> --title "Create a charge" [--manual]
  python3 scripts/scaffold.py webhook UC-001 <event.type> --match "data.charge={{charge_id}}" [--title "..."]

Every file gets the method, URL, a sample body built from the spec, a default
assertion and tags. Claude then adjusts the body, assertions and chaining.
"""

import argparse
import json
import re
import sys

from lib.common import (CASE_CATEGORIES, CONTRACTS, ENDPOINTS, FLOWS, USECASES, dump_yaml, find_operation,
                        flow_dir, index, load_spec, load_yaml, next_id, op_hash, read_ledger, rel,
                        safe_filename, sample_from_schema, slug, write_ledger)

SETTINGS = {"encodeUrl": True, "timeout": 0, "followRedirects": True, "maxRedirects": 5}


def expected_status(op, category):
    codes = sorted(str(c) for c in (op.get("responses") or {}))
    ok = [c for c in codes if c.startswith("2")] or ["200"]
    if category == "auth":
        return "401"
    if category in ("required", "invalid"):
        return next((c for c in ("400", "422") if c in codes), "400")
    if category == "errors":
        return next((c for c in codes if c.startswith("4")), "404")
    return ok[0]


def build_request(name, seq, tags, path, method, op, shared, status, docs, auth="inherit"):
    url_path = re.sub(r"\{([^}]+)\}", r"{{\1}}", path)
    params = []
    for prm in list(shared or []) + list(op.get("parameters") or []):
        if prm.get("in") == "query" and prm.get("required"):
            value = prm.get("example", (prm.get("schema") or {}).get("example", "REPLACE"))
            params.append({"name": prm["name"], "value": str(value), "type": "query"})
    query = "&".join(f"{p['name']}={p['value']}" for p in params)
    http = {"method": method.upper(), "url": "{{base_url}}" + url_path + (f"?{query}" if query else "")}
    if params:
        http["params"] = params
    headers = [{"name": "accept", "value": "application/json"}]
    content = ((op.get("requestBody") or {}).get("content") or {})
    media = content.get("application/json")
    if media is not None:
        body = media.get("example")
        if body is None and media.get("examples"):
            body = next(iter(media["examples"].values())).get("value")
        if body is None:
            body = sample_from_schema(media.get("schema") or {})
        headers.append({"name": "content-type", "value": "application/json"})
        http["headers"] = headers
        http["body"] = {"type": "json", "data": json.dumps(body, indent=2, default=str)}
    else:
        http["headers"] = headers
    http["auth"] = auth
    return {
        "info": {"name": name, "type": "http", "seq": seq, "tags": tags},
        "http": http,
        "runtime": {"assertions": [{"expression": "res.status", "operator": "eq", "value": status}]},
        "settings": SETTINGS,
        "docs": docs,
    }


def ensure_folder(folder, name, seq):
    folder.mkdir(parents=True, exist_ok=True)
    meta = folder / "folder.yml"
    if not meta.exists():
        dump_yaml({"info": {"name": name, "type": "folder", "seq": seq}, "request": {"auth": "inherit"}}, meta)


def get_op(spec, op_id):
    found = find_operation(spec, op_id)
    if not found:
        sys.exit(f"Operation {op_id!r} not found. Check ledger/operations.csv for the exact op_id.")
    return found


def cmd_case(args):
    spec, _ = load_spec()
    ops = index(read_ledger("operations"), "op_id")
    if args.op_id not in ops:
        sys.exit(f"{args.op_id!r} is not in ledger/operations.csv. Run scripts/inventory.py first.")
    row = ops[args.op_id]
    tags = index(read_ledger("tags"), "tag")
    folder = ENDPOINTS / tags[row["tag"]]["folder"]
    ensure_folder(folder, tags[row["tag"]]["folder"], len(list(ENDPOINTS.glob("*/folder.yml"))) + 1)
    path, method, op, shared = get_op(spec, args.op_id)
    cases = read_ledger("cases")
    if args.what and "," in args.categories:
        sys.exit("--what describes one case: give a single category (one call per case)")
    for category in args.categories.split(","):
        category = category.strip()
        if category not in CASE_CATEGORIES:
            sys.exit(f"Unknown category {category!r}. Use: {', '.join(CASE_CATEGORIES)}")
        case_id = next_id(f"{row['tag_code']}-{method.upper()}-", [c["case_id"] for c in cases])
        base = (args.title or row["summary"] or args.op_id).strip().rstrip(".")
        # The title says what the case tests, so the file list reads like a test plan.
        if args.what:
            base = f"{base} - {args.what.strip()}"
        title = base if category == "happy" else f"{base} ({category})"
        seq = len(list(folder.glob("*.yml")))
        docs = (f"{method.upper()} {path}: {row['summary']}\n\nCase ({category}): TODO, one or two sentences on "
                f"what this case proves and anything the live API does differently from the spec.")
        auth = "none" if category == "auth" else "inherit"
        data = build_request(f"{case_id} {title}", seq, ["case", row["tag_code"], category],
                             path, method, op, shared, expected_status(op, category), docs, auth)
        target = folder / f"{safe_filename(case_id + ' ' + title)}.yml"
        dump_yaml(data, target)
        cases.append({"case_id": case_id, "op_id": args.op_id, "category": category, "title": title,
                      "status": "not-tested", "spec_hash": op_hash(spec, op, shared)})
        print(f"{case_id}  {rel(target)}")
    write_ledger("cases", cases)


def read_usecase(uc_id):
    files = sorted(USECASES.glob(f"{uc_id}-*.md")) + sorted(USECASES.glob(f"{uc_id}.md"))
    if not files:
        sys.exit(f"No usecases/{uc_id}-*.md found. Write the use case request first (see usecases/_TEMPLATE.md).")
    text = files[0].read_text(encoding="utf-8")
    title = re.search(r"^#\s*UC-\d{3}:?\s*(.+)$", text, re.M)
    requested = re.search(r"Requested by:\s*([^·\n]+)", text)
    approved = re.search(r"Approved by:\s*([^·\n]+)", text)
    guide = re.search(r"Guide target:\s*([^·\n]+)", text)
    clean = lambda m: m.group(1).strip() if m and not m.group(1).strip().startswith("<") else ""
    return files[0], (title.group(1).strip() if title else uc_id), clean(requested), clean(approved), clean(guide)


def cmd_flow(args):
    _, title, requested, approved, guide = read_usecase(args.uc_id)
    flows = read_ledger("flows")
    existing = flow_dir(args.uc_id)
    folder = existing or FLOWS / f"{args.uc_id}-{slug(title)}"
    ensure_folder(folder, folder.name, len(list(FLOWS.glob("*/folder.yml"))) + 1)
    if args.uc_id not in {f["uc_id"] for f in flows}:
        flows.append({"uc_id": args.uc_id, "title": title, "steps": "0", "automation": "full",
                      "status": "not-tested", "requested_by": requested, "approved": approved,
                      "guide_target": guide})
        write_ledger("flows", flows)
    print(f"{args.uc_id}  {rel(folder)}" + ("" if approved else "  (warning: use case not approved yet)"))


def cmd_step(args):
    folder = flow_dir(args.uc_id)
    if not folder:
        sys.exit(f"Flow folder for {args.uc_id} not found. Run: scaffold.py flow {args.uc_id}")
    spec, _ = load_spec()
    path, method, op, shared = get_op(spec, args.op_id)
    n = len([p for p in folder.glob("Step *.yml")]) + 1
    tags = ["flow", args.uc_id] + (["manual"] if args.manual else [])
    docs = (f"{method.upper()} {path}\n\nStep {n}: TODO, explain this step for a developer following the guide: "
            f"why it is needed, which fields matter, and what to keep for the next step.")
    data = build_request(f"{args.uc_id} Step {n} - {args.title}", n, tags, path, method, op, shared,
                         expected_status(op, "happy"), docs)
    data["runtime"]["scripts"] = [{"type": "after-response",
                                   "code": "// Keep what the next steps need, e.g.:\n// bru.setVar(\"resource_id\", res.body.id);"}]
    target = folder / f"{safe_filename(f'Step {n} - {args.title}')}.yml"
    dump_yaml(data, target)
    flows = read_ledger("flows")
    for f in flows:
        if f["uc_id"] == args.uc_id:
            f["steps"] = str(n)
            if args.manual and f["automation"] == "full":
                f["automation"] = "partial"
    write_ledger("flows", flows)
    print(f"{args.uc_id} step {n}  {rel(target)}")


def cmd_webhook(args):
    """A step that waits for the webhook the previous step triggers, and asserts it validated."""
    folder = flow_dir(args.uc_id)
    if not folder:
        sys.exit(f"Flow folder for {args.uc_id} not found. Run: scaffold.py flow {args.uc_id}")
    steps = sorted(folder.glob("Step *.yml"), key=lambda p: (load_yaml(p).get("info") or {}).get("seq", 0))
    if not steps:
        sys.exit("A webhook step needs a previous step that triggers the event.")
    # Stamp the trigger time on the previous step, so older events are never picked up.
    trigger = load_yaml(steps[-1])
    scripts = trigger.setdefault("runtime", {}).setdefault("scripts", [])
    if not any("webhook_since" in x.get("code", "") for x in scripts):
        scripts.insert(0, {"type": "before-request", "code": 'bru.setVar("webhook_since", Date.now());'})
        dump_yaml(trigger, steps[-1])
    matches = args.match or []
    if not matches:
        print("warning: no --match: any event of this type would be accepted. Match on the resource the flow created.")
    query = "&".join([f"type={args.event_type}"] + [f"match={m}" for m in matches] +
                     ["since={{webhook_since}}", f"timeout={args.timeout}", "settle=2"])
    n = len(steps) + 1
    title = args.title or f"Receive the {args.event_type} webhook"
    contract = CONTRACTS / f"{args.event_type}.schema.json"
    docs = (f"Webhook `{args.event_type}`, sent by the provider after the previous step.\n\n"
            "TODO: when it arrives, what the integrator should do with it, and which fields matter.")
    data = {
        "info": {"name": f"{args.uc_id} Step {n} - {title}", "type": "http", "seq": n,
                 "tags": ["flow", args.uc_id, "webhook"]},
        "http": {"method": "GET", "url": "{{webhook_url}}/events/wait?" + query, "auth": "none"},
        "runtime": {
            "assertions": [
                {"expression": "res.status", "operator": "eq", "value": "200"},
                {"expression": "res.body.validation.ok", "operator": "eq", "value": "true"},
            ],
            "scripts": [{"type": "after-response",
                         "code": "// Keep what the next steps need from the event, e.g.:\n"
                                 "// bru.setVar(\"dispute_id\", res.body.event.body.data.id);"}],
        },
        "settings": {**SETTINGS, "timeout": 0},
        "docs": docs,
    }
    target = folder / f"{safe_filename(f'Step {n} - {title}')}.yml"
    dump_yaml(data, target)
    events = read_ledger("events")
    if args.event_type not in {e["event_type"] for e in events}:
        source = json.loads(contract.read_text()).get("x-source", "none") if contract.exists() else "none"
        events.append({"event_type": args.event_type, "source": source, "status": "not-tested",
                       "contract": rel(contract) if contract.exists() else "", "triggered_by": args.uc_id})
        write_ledger("events", events)
    flows = read_ledger("flows")
    for f in flows:
        if f["uc_id"] == args.uc_id:
            f["steps"] = str(n)
    write_ledger("flows", flows)
    print(f"{args.uc_id} step {n}  {rel(target)}" + ("" if contract.exists() else
          f"\n  no contract yet for {args.event_type}: add it from the client docs, or draft it after the first capture"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("case")
    c.add_argument("op_id")
    c.add_argument("--categories", default="happy")
    c.add_argument("--title")
    c.add_argument("--what", help='what this case tests, e.g. "name missing", "limit=0"; goes in the title')
    f = sub.add_parser("flow")
    f.add_argument("uc_id")
    s = sub.add_parser("step")
    s.add_argument("uc_id")
    s.add_argument("op_id")
    s.add_argument("--title", required=True)
    s.add_argument("--manual", action="store_true", help="step a person does by hand (browser, 3DS)")
    w = sub.add_parser("webhook")
    w.add_argument("uc_id")
    w.add_argument("event_type")
    w.add_argument("--match", action="append", help='correlation, e.g. "data.charge={{charge_id}}" (repeatable)')
    w.add_argument("--title")
    w.add_argument("--timeout", type=int, default=60)
    args = ap.parse_args()
    {"case": cmd_case, "flow": cmd_flow, "step": cmd_step, "webhook": cmd_webhook}[args.cmd](args)


if __name__ == "__main__":
    main()
