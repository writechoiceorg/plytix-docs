#!/usr/bin/env python3
"""Small, safe edits to the ledger, so nobody hand-edits CSVs.

Usage:
  python3 scripts/ledger.py set <CASE_ID|UC-NNN|F-NNN|K-NNN|event.type> key=value [key=value ...]
  python3 scripts/ledger.py finding --ref <CASE_ID|UC-NNN|event.type> --category <category> --summary "..."
                                    [--param <field>] [--severity blocker|contradiction|question]
                                    [--expected "..." --actual "..."] [--spec <pointer>]
                                    [--step N | --evidence path#example] [--force]
  python3 scripts/ledger.py show <ID>
  python3 scripts/ledger.py known --op <op_id> [--param <field>] --behavior "..." --verdict correct|incorrect
                                  --source "..."
  python3 scripts/ledger.py dismiss <F-NNN> --verdict correct|incorrect --source "..."
  python3 scripts/ledger.py import-known <file.csv>   columns: op_id,param,behavior,verdict,source
  python3 scripts/ledger.py remove <event.type>     drop a webhook event row created by mistake (typo in a wait step)
  python3 scripts/ledger.py issue [I-NNN] --audience engineering|docs|account --title "..." --impact "..."
                                  --action "..." [--findings F-001,F-004] [--cases PET-GET-002,UC-003]

An issue is what the client reads in reports/report.md: one root cause, in plain words, with what
we need from them. Findings with the same cause (the same wrong status code on 14 endpoints) link
to one issue; its affected endpoints are listed from them. Account issues (a feature or provider
not enabled on the test account) link the blocked cases they hold up, not findings. With an
I-NNN, the given fields are updated and the listed items linked; `set F-NNN issue=` unlinks one.

A finding's severity defaults from its category (api-defect: blocker, spec-mismatch: contradiction,
docs-gap: question). Its evidence example is named "F-NNN <summary>" so it is easy to find in Bruno
and is never cleaned up (a failure is renamed; a pass is copied, so the request keeps its pass example).
The finding also remembers what the request sent, so a later pass with a changed input is not
mistaken for a fix.

Changing a case's title or category (set <CASE_ID> title="..." / category=...) renames its Bruno
file and request too, and every evidence pointer follows. A finding on a parameter the team already confirmed (ledger/known.csv) is
refused: that question was answered once already.

Examples:
  ledger.py set PET-POST-002 failure_category=spec-mismatch
  ledger.py set PET-GET-004 status=blocked note="needs a sold pet; sandbox has none"
  ledger.py set UC-002 approved="Ana, 2026-10-15"
  ledger.py finding --ref PET-POST-002 --category spec-mismatch --param name --summary "name accepts numbers" \
            --expected "400: the spec says name is a string" --actual "201, name stored as 123"
  ledger.py dismiss F-004 --verdict correct --source "Marcos: the team knows, spec to be updated"
  ledger.py issue --audience engineering --title "Requests without an API key are rejected as malformed" \
            --impact "Developers who forget the key get a 400 and look for a problem in their request body." \
            --action "Return 401 when the API key is missing, as the spec documents." --findings F-002,F-005,F-007
"""

import argparse
import csv
import re
import sys
from collections import Counter

from lib.common import (AUDIENCES, CASE_CATEGORIES, COLUMNS, ISSUE_STATUSES, DEFAULT_SEVERITY, FAILURE_CATEGORIES, FINDING_STATUSES, REPORTABLE, ROOT,
                        RUN_FAIL, RUN_PASS, SEVERITIES, STATUSES, VERDICTS, bruno_index, dump_yaml, find_spec,
                        flow_dir, load_spec, load_yaml, locate_param, next_id, read_ledger, rel, request_hash,
                        safe_filename, today, write_ledger)

ALLOWED = {
    "status": STATUSES + FINDING_STATUSES + ISSUE_STATUSES,
    "audience": AUDIENCES,
    "failure_category": FAILURE_CATEGORIES + [""],
    "category": FAILURE_CATEGORIES,
    "severity": SEVERITIES,
    "verdict": VERDICTS,
}


def locate(item_id):
    if item_id.startswith("F-"):
        return "findings", "finding_id"
    if item_id.startswith("K-"):
        return "known", "known_id"
    if item_id.startswith("I-"):
        return "issues", "issue_id"
    if item_id.startswith("UC-"):
        return "flows", "uc_id"
    if any(r["event_type"] == item_id for r in read_ledger("events")):
        return "events", "event_type"
    return "cases", "case_id"


def find_row(item_id):
    name, key = locate(item_id)
    rows = read_ledger(name)
    row = next((r for r in rows if r[key] == item_id), None)
    if row is None:
        sys.exit(f"{item_id} not found in ledger/{name}.csv")
    return name, rows, row


def op_of(name, row, ref):
    """The operation a finding is about: the case's op_id, or the flow/event ID itself."""
    return row.get("op_id") if name == "cases" else ref


def matching_known(op_id, param):
    return [k for k in read_ledger("known") if k["op_id"] == op_id and k["param"] == (param or "")]


def name_evidence(evidence, fid, summary):
    """Name the evidence example 'F-NNN <summary>' and return the new pointer.

    Automatic examples are cleaned up by record.py; a named one stays, and a reviewer finds it in
    the Bruno app by the finding ID. A failure is renamed. A pass (a docs gap on a passing request)
    is copied instead: it may be the only pass of a case or flow step, which the READMEs and
    check.py need.
    """
    if "#" not in evidence:
        return evidence
    path, old = evidence.split("#", 1)
    if not old.startswith((RUN_FAIL, RUN_PASS)):
        return evidence  # already named, maybe by another finding from the same run
    file = ROOT / path
    if not file.exists():
        return evidence
    data = load_yaml(file)
    example = next((e for e in data.get("examples") or [] if e.get("name") == old), None)
    if example is None:
        return evidence
    named = f"{fid} {summary}"[:80].rstrip()
    if old.startswith(RUN_PASS):
        data["examples"].append({**example, "name": named})
        dump_yaml(data, file)
        return f"{path}#{named}"  # the case or step still points at its pass
    example["name"] = named
    dump_yaml(data, file)
    new = f"{path}#{named}"
    # Anything else pointing at the old name (the case row, a finding from the same run) follows it.
    for ledger in ("cases", "events", "findings"):
        rows = read_ledger(ledger)
        changed = False
        for r in rows:
            if r.get("evidence") == evidence:
                r["evidence"], changed = new, True
        if changed:
            write_ledger(ledger, rows)
    return new


def case_title(title, old_category, new_category):
    """Move the "(category)" suffix of a case title to the new category, keeping what it tests."""
    m = re.match(r"^(.*?)\s*\(" + re.escape(old_category) + r"\)$", title or "")
    base = m.group(1) if m else title
    return base if new_category == "happy" else f"{base} ({new_category})"


def rename_case(row, old_category):
    """Make the Bruno file and request name match the ledger: '<CASE_ID> <title>'."""
    case_files, _ = bruno_index()
    file = case_files.get(row["case_id"])
    if not file:
        print(f"note: no Bruno file for {row['case_id']}, only the ledger changed")
        return
    data = load_yaml(file)
    name = f"{row['case_id']} {row['title']}".strip()
    target = file.with_name(f"{safe_filename(name)}.yml")
    if target != file and target.exists():
        sys.exit(f"{rel(target)} already exists: choose another title")
    data.setdefault("info", {})["name"] = name
    tags = data["info"].get("tags") or []
    if old_category in tags and old_category != row["category"]:
        data["info"]["tags"] = [row["category"] if t == old_category else t for t in tags]
    if isinstance(data.get("docs"), str):
        data["docs"] = data["docs"].replace(f"Case ({old_category})", f"Case ({row['category']})")
    if row["category"] == "auth" and old_category != "auth":
        print("note: auth cases usually send no credentials: check the request's auth (none)")
    dump_yaml(data, file)
    if target != file:
        file.rename(target)
        old, new = rel(file), rel(target)
        for ledger in ("cases", "events", "findings"):
            rows = read_ledger(ledger)
            changed = False
            for r in rows:
                if r.get("evidence", "").split("#", 1)[0] == old:
                    r["evidence"], changed = new + r["evidence"][len(old):], True
            if changed:
                write_ledger(ledger, rows)
    print(f"{row['case_id']}: file {rel(target)}")


def cmd_set(args):
    name, rows, row = find_row(args.id)
    old_category, old_title = row.get("category"), row.get("title")
    for pair in args.pairs:
        if "=" not in pair:
            sys.exit(f"Expected key=value, got {pair!r}")
        k, v = pair.split("=", 1)
        if k not in COLUMNS[name]:
            sys.exit(f"{k!r} is not a column of {name}.csv: {', '.join(COLUMNS[name])}")
        # A case's category is a case category (happy, auth...); a finding's is a failure category.
        allowed = CASE_CATEGORIES if (name, k) == ("cases", "category") else ALLOWED.get(k)
        if allowed and v not in allowed:
            sys.exit(f"{k}={v!r} not allowed. Use one of: {', '.join(x for x in allowed if x)}")
        if k == "issue" and v and v not in {i["issue_id"] for i in read_ledger("issues")}:
            sys.exit(f"{v} is not in ledger/issues.csv: create it with ledger.py issue")
        row[k] = v
    if name == "cases" and row["category"] != old_category and row["title"] == old_title:
        row["title"] = case_title(old_title, old_category, row["category"])
    write_ledger(name, rows)
    print(f"{args.id}: " + ", ".join(args.pairs))
    if name == "cases" and (row["title"] != old_title or row["category"] != old_category):
        rename_case(row, old_category)


def cmd_finding(args):
    if args.category not in REPORTABLE:
        sys.exit(f"Findings are for {', '.join(sorted(REPORTABLE))}. "
                 "test-defect and environment are fixed or re-run, not reported.")
    severity = args.severity or DEFAULT_SEVERITY[args.category]
    if severity not in SEVERITIES:
        sys.exit(f"severity {severity!r} not one of {', '.join(SEVERITIES)}")
    name, refs, ref = find_row(args.ref)
    if name in ("findings", "known"):
        sys.exit("--ref is the case, flow or webhook event the finding is about")
    op_id = op_of(name, ref, args.ref)

    known = matching_known(op_id, args.param)
    if known and not args.force:
        k = known[0]
        if k["verdict"] == "incorrect" and name in ("cases", "events"):
            # A known bug: link it so the failure counts as known and isn't re-run or re-asked.
            if ref.get("status") == "fail" and not ref.get("failure_category"):
                ref["failure_category"] = args.category
            ref["finding_id"] = k["known_id"]
            write_ledger(name, refs)
        advice = ("linked as a known failure" if k["verdict"] == "incorrect"
                  else "the API is right: make the test assert this behavior instead (test-defect)")
        sys.exit(f"{k['known_id']} already covers {op_id} {args.param or '(whole operation)'} "
                 f"({k['verdict']}: {k['behavior']}; {k['source']}). Not a new finding: {advice}. "
                 "Use --force only if this is a different problem.")
    others = [k for k in read_ledger("known") if k["op_id"] == op_id and k["param"] != (args.param or "")]
    if others and not args.param:
        print("note: known behaviors on this operation, pass --param if one of them is this: "
              + "; ".join(f"{k['known_id']} {k['param'] or '-'}: {k['behavior']}" for k in others[:5]))

    evidence = args.evidence or ref.get("evidence", "")
    if args.step and name == "flows":
        folder = flow_dir(args.ref)
        step = next(iter(sorted(folder.glob(f"Step {args.step} -*.yml")))) if folder else None
        fails = [e["name"] for e in (load_yaml(step).get("examples") or []) if str(e.get("name", "")).startswith(RUN_FAIL)] if step else []
        if not fails:
            sys.exit(f"no saved failure for {args.ref} step {args.step}: run the flow first")
        evidence = f"{rel(step)}#{fails[-1]}"
    if not evidence:
        sys.exit("No evidence: run the case first (record.py saves the example) or pass --evidence path#example")

    spec_ref = args.spec or ""
    if not spec_ref and args.param and find_spec():
        spec, _ = load_spec()
        spec_ref = locate_param(spec, op_id, args.param)
        if not spec_ref:
            print(f"note: {args.param!r} is not described in the spec for {op_id} (fine for an undocumented field)")

    evidence_file = ROOT / evidence.split("#", 1)[0]
    sent = request_hash(load_yaml(evidence_file)) if evidence_file.is_file() else ""
    findings = read_ledger("findings")
    fid = next_id("F-", [f["finding_id"] for f in findings])
    findings.append({"finding_id": fid, "ref": args.ref, "category": args.category, "severity": severity,
                     "param": args.param or "", "status": "open", "evidence": evidence, "summary": args.summary,
                     "expected": args.expected or "", "actual": args.actual or "", "spec_ref": spec_ref,
                     "reported_on": "", "request_hash": sent})
    write_ledger("findings", findings)
    if name in ("cases", "events"):
        if ref.get("status") == "fail" and not ref.get("failure_category"):
            ref["failure_category"] = args.category
        # Link the finding that explains the failure; extra findings (e.g. a docs gap on a
        # passing event) don't replace it.
        if not ref.get("finding_id") or ref.get("failure_category") == args.category:
            ref["finding_id"] = fid
        write_ledger(name, refs)
    named = name_evidence(evidence, fid, args.summary)
    if named != evidence:
        findings = read_ledger("findings")
        next(f for f in findings if f["finding_id"] == fid)["evidence"] = named
        write_ledger("findings", findings)
    print(f"{fid} ({severity}, {args.category}) on {args.ref}{' ' + args.param if args.param else ''}: {args.summary}")


def add_known(op_id, param, behavior, verdict, source, rows=None):
    if verdict not in VERDICTS:
        sys.exit(f"verdict {verdict!r} not one of {', '.join(VERDICTS)}")
    rows = read_ledger("known") if rows is None else rows
    same = next((k for k in rows if k["op_id"] == op_id and k["param"] == (param or "")
                 and k["behavior"] == behavior), None)
    if same:
        return same, False
    row = {"known_id": next_id("K-", [k["known_id"] for k in rows]), "op_id": op_id, "param": param or "",
           "behavior": behavior, "verdict": verdict, "source": source, "added_on": today()}
    rows.append(row)
    write_ledger("known", rows)
    return row, True


def cmd_known(args):
    ops = {o["op_id"] for o in read_ledger("operations")}
    if args.op not in ops and not args.op.startswith("UC-"):
        print(f"warning: {args.op!r} is not an op_id in ledger/operations.csv")
    row, added = add_known(args.op, args.param, args.behavior, args.verdict, args.source)
    print(f"{row['known_id']} ({row['verdict']}) {row['op_id']} {row['param'] or '-'}: {row['behavior']}"
          + ("" if added else " (already recorded)"))


def cmd_dismiss(args):
    _, findings, finding = find_row(args.id)
    if not args.id.startswith("F-"):
        sys.exit("dismiss takes a finding ID (F-NNN)")
    name, refs, ref = find_row(finding["ref"])
    behavior = finding["summary"] + (f" (actual: {finding['actual']})" if finding["actual"] else "")
    row, _ = add_known(op_of(name, ref, finding["ref"]), finding["param"], behavior, args.verdict,
                       f"{args.source} (from {args.id})")
    finding["status"] = "known"
    write_ledger("findings", findings)
    if name in ("cases", "events") and ref.get("finding_id") == args.id:
        if args.verdict == "correct":
            # The API is right and the test expected otherwise: the test needs fixing.
            ref["failure_category"], ref["finding_id"] = ("test-defect" if ref.get("status") == "fail" else ""), ""
        else:
            ref["finding_id"] = row["known_id"]
        write_ledger(name, refs)
    hint = (f"; fix {finding['ref']} to assert the real behavior and re-run it" if args.verdict == "correct"
            and ref.get("status") == "fail" else "")
    print(f"{args.id} marked known as {row['known_id']} ({args.verdict}){hint}")


def cmd_import_known(args):
    rows = read_ledger("known")
    added = skipped = 0
    with open(args.file, newline="", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            op_id, behavior = (r.get("op_id") or "").strip(), (r.get("behavior") or "").strip()
            verdict = (r.get("verdict") or "").strip().lower()
            if not op_id or not behavior or verdict not in VERDICTS:
                print(f"line {i}: skipped, needs op_id, behavior and verdict ({'/'.join(VERDICTS)})")
                skipped += 1
                continue
            _, new = add_known(op_id, (r.get("param") or "").strip(), behavior, verdict,
                               (r.get("source") or args.file).strip(), rows)
            added += new
            skipped += not new
    print(f"known behaviors: {added} added, {skipped} skipped, {len(rows)} in ledger/known.csv")


def linked_to(issue_id):
    """Everything that points at an issue: findings, cases and flows."""
    return [(name, r) for name in ("findings", "cases", "flows") for r in read_ledger(name) if r["issue"] == issue_id]


def cmd_issue(args):
    issues = read_ledger("issues")
    fields = {k: getattr(args, k) for k in ("audience", "title", "impact", "action") if getattr(args, k)}
    if args.id:
        row = next((i for i in issues if i["issue_id"] == args.id), None)
        if row is None:
            sys.exit(f"{args.id} not found in ledger/issues.csv")
    else:
        missing = [k for k in ("audience", "title", "impact", "action") if k not in fields]
        if missing:
            sys.exit("A new issue needs " + ", ".join(f"--{k}" for k in missing)
                     + ". The client reads these as written: plain words, no IDs or error codes.")
        row = {"issue_id": next_id("I-", [i["issue_id"] for i in issues]), "status": "open"}
        issues.append(row)
    if fields.get("audience", row.get("audience")) not in AUDIENCES:
        sys.exit(f"--audience must be one of {', '.join(AUDIENCES)}")
    row.update(fields)
    write_ledger("issues", issues)

    ids = [x.strip() for x in (args.findings or "").split(",") + (args.cases or "").split(",") if x.strip()]
    for item in ids:
        name, rows, target = find_row(item)
        if name not in ("findings", "cases", "flows"):
            sys.exit(f"{item}: only findings, cases and flows link to an issue")
        if name == "findings" and row["audience"] == "account":
            print(f"note: {item} is a finding, but {row['issue_id']} is an account issue. A feature that isn't "
                  "enabled on the test account is a blocked case, not a finding (docs/standards.md).")
        if name in ("cases", "flows") and target["status"] not in ("blocked", "indeterminate"):
            print(f"note: {item} is {target['status'] or 'not-tested'}, not blocked: the report lists it as waiting "
                  "on this issue only while it's blocked or indeterminate")
        target["issue"] = row["issue_id"]
        write_ledger(name, rows)
    links = linked_to(row["issue_id"])
    n = Counter(name for name, _ in links)
    print(f"{row['issue_id']} ({row['audience']}, {row['status']}) {row['title']}: "
          f"linked {n['findings']} finding(s), {n['cases'] + n['flows']} blocked case(s) or flow(s)")


def cmd_show(args):
    _, _, row = find_row(args.id)
    for k, v in row.items():
        if v:
            print(f"{k}: {v}")
    if args.id.startswith("I-"):
        for name, r in linked_to(args.id):
            key = {"findings": "finding_id", "cases": "case_id", "flows": "uc_id"}[name]
            print(f"linked: {r[key]} ({r['status']}) {r.get('summary') or r.get('title')}")


def cmd_remove(args):
    events = read_ledger("events")
    row = next((e for e in events if e["event_type"] == args.id), None)
    if row is None:
        sys.exit(f"{args.id} is not a webhook event in ledger/events.csv (only event rows can be removed)")
    if row["status"] == "pass" or row["source"] in ("spec", "docs") or row["finding_id"]:
        sys.exit(f"{args.id} has a contract, a pass or a finding: fix it instead of removing it")
    write_ledger("events", [e for e in events if e is not row])
    print(f"removed {args.id} from ledger/events.csv")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("set")
    s.add_argument("id")
    s.add_argument("pairs", nargs="+")
    f = sub.add_parser("finding")
    f.add_argument("--ref", required=True)
    f.add_argument("--category", required=True)
    f.add_argument("--summary", required=True)
    f.add_argument("--param", help="the field, parameter or header it is about; omit for the whole operation")
    f.add_argument("--severity", help="blocker, contradiction or question (default: from the category)")
    f.add_argument("--expected", help="what the spec or common sense says should happen, one line")
    f.add_argument("--actual", help="what the API really did, one line")
    f.add_argument("--spec", help="JSON pointer to what the spec says (default: found from --param)")
    f.add_argument("--evidence")
    f.add_argument("--step", type=int, help="for a flow: use that step's latest saved failure as evidence")
    f.add_argument("--force", action="store_true", help="record it even if a known behavior covers this parameter")
    sh = sub.add_parser("show")
    sh.add_argument("id")
    k = sub.add_parser("known")
    k.add_argument("--op", required=True, help="op_id (or UC-NNN / event type)")
    k.add_argument("--param", default="")
    k.add_argument("--behavior", required=True)
    k.add_argument("--verdict", required=True)
    k.add_argument("--source", required=True, help="who confirmed it, and when")
    d = sub.add_parser("dismiss")
    d.add_argument("id")
    d.add_argument("--verdict", required=True)
    d.add_argument("--source", required=True)
    im = sub.add_parser("import-known")
    im.add_argument("file")
    rm = sub.add_parser("remove")
    rm.add_argument("id")
    i = sub.add_parser("issue")
    i.add_argument("id", nargs="?", help="I-NNN to update; omit to create a new issue")
    i.add_argument("--audience", help="engineering (API fix), docs (spec or docs correction), account (setup needed)")
    i.add_argument("--title", help="the problem as the client would say it, one line")
    i.add_argument("--impact", help="what happens and why it matters to their developers, one or two sentences")
    i.add_argument("--action", help="what we need from them, one or two sentences")
    i.add_argument("--findings", help="comma-separated F-NNN to link")
    i.add_argument("--cases", help="comma-separated blocked case IDs or UC-NNN to link")
    args = ap.parse_args()
    {"set": cmd_set, "finding": cmd_finding, "show": cmd_show, "known": cmd_known, "dismiss": cmd_dismiss,
     "import-known": cmd_import_known, "remove": cmd_remove, "issue": cmd_issue}[args.cmd](args)
    if args.cmd in ("set", "finding", "dismiss", "known", "import-known", "issue"):
        # Keep the findings page and the client report in step with the ledger.
        from build_docs import client_report, findings_page
        findings_page()
        client_report()


if __name__ == "__main__":
    main()
