#!/usr/bin/env python3
"""Validate that the ledger, the Bruno files and the spec agree. Exit 1 on errors.

Usage: python3 scripts/check.py [--quiet]

Errors block the end of a phase (and the Stop hook). Warnings are gaps to
plan for, such as operations with no cases yet.
"""

import re
import sys

import json

from lib.common import (AUDIENCES, AUTOMATION, CASE_CATEGORIES, COLLECTION, CONTRACT_SOURCES, FAILURE_CATEGORIES,
                        FINDING_STATUSES, REPORTABLE, ROOT, SEVERITIES, STATUSES, VERDICTS, ISSUE_STATUSES, bruno_index, find_spec,
                        flow_dir, has_assertion, index, is_webhook_step, iter_operations, load_spec,
                        load_yaml, read_ledger, request_files, request_name)

SECRET_NAME = re.compile(r"(secret|password|token|api[_-]?key|authorization|client[_-]?id)", re.I)
SECRET_VALUE = re.compile(r"^(Bearer\s+)?[A-Za-z0-9_\-\.=+/]{24,}$")

# Words that mean something to us and nothing to the client. Checked in the text people write for the
# client report (issue title, impact, action and the summary block). Codes belong in the appendix.
JARGON = [
    (re.compile(r"\b(?:F|K|I|UC)-\d{3}\b"), "an internal ID the client can't look up"),
    (re.compile(r"\b[A-Z][A-Z0-9]*-(?:GET|PUT|POST|DELETE|PATCH|OPTIONS|HEAD|TRACE)-\d{3}\b"), "a case ID"),
    (re.compile(r"\b\w+DTO\b"), "a schema class name; describe the field or the response instead"),
    (re.compile(r"\b\w+Using(?:GET|POST|PUT|DELETE|PATCH)\b"), "an operationId; use the method and path"),
    (re.compile(r"\b(?:blockers?|contradictions?)\b", re.I), "our severity label"),
    (re.compile(r"\b(?:" + "|".join(map(re.escape, FAILURE_CATEGORIES)) + r")\b"), "our failure category"),
    (re.compile(r"\b[A-Z][A-Z0-9]+_[A-Z0-9_]*\d{2,}\b"), "an error code; say what it means (the code goes in the appendix)"),
    (re.compile(r"\b(?:error[ _]?)?code\s*[=:]?\s*\d{2,}\b", re.I), "an error code; say what it means"),
    (re.compile(r"same root cause as", re.I), "a cross-reference; one issue should hold the whole cause"),
]


def jargon(text, op_ids):
    hits = [f"{m.group(0)!r} ({why})" for rx, why in JARGON for m in [rx.search(text or "")] if m]
    hits += [f"{o!r} (an operationId; use the method and path)" for o in op_ids if re.search(rf"\b{re.escape(o)}\b", text or "")]
    return hits


def example_exists(evidence):
    if "#" not in evidence:
        return False
    path, name = evidence.split("#", 1)
    file = ROOT / path
    return file.exists() and any(e.get("name") == name for e in load_yaml(file).get("examples") or [])


def main():
    errors, warnings = [], []
    ops = index(read_ledger("operations"), "op_id")
    cases = read_ledger("cases")
    flows = read_ledger("flows")
    findings = index(read_ledger("findings"), "finding_id")
    known = index(read_ledger("known"), "known_id")
    # A reportable failure is explained by a finding, or by a behavior the team already confirmed.
    explained = set(findings) | set(known)
    case_files, step_files = bruno_index()

    if find_spec():
        spec, _ = load_spec()
        n = sum(1 for _ in iter_operations(spec))
        if n != len(ops):
            errors.append(f"spec has {n} operations, ledger/operations.csv has {len(ops)}: run scripts/inventory.py")
    else:
        warnings.append("no spec in reference/")

    ids = set()
    for c in cases:
        cid = c["case_id"]
        if cid in ids:
            errors.append(f"{cid}: duplicate case ID in cases.csv")
        ids.add(cid)
        if c["op_id"] not in ops:
            errors.append(f"{cid}: op_id {c['op_id']!r} not in operations.csv")
        if c["category"] not in CASE_CATEGORIES:
            errors.append(f"{cid}: category {c['category']!r} not one of {', '.join(CASE_CATEGORIES)}")
        if c["status"] not in STATUSES:
            errors.append(f"{cid}: status {c['status']!r} not one of {', '.join(STATUSES)}")
        if c["failure_category"] and c["failure_category"] not in FAILURE_CATEGORIES:
            errors.append(f"{cid}: failure_category {c['failure_category']!r} is not valid")
        if c["status"] == "fail" and not c["failure_category"]:
            errors.append(f"{cid}: failed but has no failure_category")
        if c["failure_category"] in REPORTABLE and c["finding_id"] not in explained:
            errors.append(f"{cid}: {c['failure_category']} needs a finding (scripts/ledger.py finding --ref {cid} ...)")
        if c["status"] in ("blocked", "indeterminate") and not c["note"]:
            errors.append(f"{cid}: {c['status']} needs a note saying why")
        if c["status"] == "pass" and not example_exists(c["evidence"]):
            errors.append(f"{cid}: pass without a saved example ({c['evidence'] or 'no evidence'})")
        f = case_files.get(cid)
        if not f:
            errors.append(f"{cid}: no Bruno file whose name starts with {cid}")
        else:
            data = load_yaml(f)
            if not has_assertion(data):
                errors.append(f"{cid}: Bruno file has no assertion or test")
            # A case whose category changed but whose name still says the old one misleads every reader.
            named = re.search(r"\(([a-z]+)\)$", request_name(data))
            if named and named.group(1) in CASE_CATEGORIES and named.group(1) != c["category"]:
                warnings.append(f"{cid}: named ({named.group(1)}) but its category is {c['category']}: "
                                f"python3 scripts/ledger.py set {cid} category={c['category']} renames it")
    for cid, f in case_files.items():
        if cid not in ids:
            errors.append(f"{cid}: Bruno file {f.name} is not in cases.csv")

    flow_ids = {fl["uc_id"] for fl in flows}
    for fl in flows:
        uid = fl["uc_id"]
        if fl["automation"] not in AUTOMATION:
            errors.append(f"{uid}: automation {fl['automation']!r} not one of {', '.join(AUTOMATION)}")
        if fl["status"] not in STATUSES:
            errors.append(f"{uid}: status {fl['status']!r} is not valid")
        if fl["status"] != "not-tested" and not fl["approved"]:
            errors.append(f"{uid}: tested but never approved by the person guiding the test")
        folder = flow_dir(uid)
        if fl["steps"] not in ("", "0") and not folder:
            errors.append(f"{uid}: has steps but no folder in collection/flows/")
        for step in step_files.get(uid, []):
            data = load_yaml(step)
            if not has_assertion(data) and "manual" not in (data.get("info") or {}).get("tags", []):
                errors.append(f"{uid}: {step.name} has no assertion")
            if fl["status"] == "pass" and not any(str(e.get("name", "")).startswith("run pass")
                                                  for e in data.get("examples") or []):
                if "manual" not in (data.get("info") or {}).get("tags", []):
                    errors.append(f"{uid}: passed but {step.name} has no saved example")
    for uid in step_files:
        if uid not in flow_ids:
            errors.append(f"{uid}: flow steps exist but no row in flows.csv (scripts/scaffold.py flow {uid})")

    for ev in read_ledger("events"):
        et = ev["event_type"]
        if ev["status"] not in STATUSES:
            errors.append(f"{et}: status {ev['status']!r} is not valid")
        if ev["source"] not in CONTRACT_SOURCES:
            errors.append(f"{et}: source {ev['source']!r} not one of {', '.join(CONTRACT_SOURCES)}")
        contract = ROOT / ev["contract"] if ev["contract"] else None
        if ev["source"] != "none" and not (contract and contract.exists()):
            errors.append(f"{et}: contract file {ev['contract'] or '(none)'} missing")
        if contract and contract.exists():
            actual = json.loads(contract.read_text(encoding="utf-8")).get("x-source", "none")
            if actual != ev["source"]:
                errors.append(f"{et}: ledger says source {ev['source']}, contract says {actual}: "
                              f"python3 scripts/ledger.py set {et} source={actual}")
            if actual == "observed":
                warnings.append(f"{et}: contract drafted from a captured payload; confirm it against the client docs")
        if ev["status"] == "pass" and not example_exists(ev["evidence"]):
            errors.append(f"{et}: pass without a saved example")
        if ev["status"] == "fail" and not ev["failure_category"]:
            errors.append(f"{et}: failed but has no failure_category")
        if ev["failure_category"] in REPORTABLE and ev["finding_id"] not in explained:
            errors.append(f"{et}: {ev['failure_category']} needs a finding (scripts/ledger.py finding --ref {et} ...)")
        if ev["status"] == "not-tested":
            warnings.append(f"{et}: webhook never captured")
    for uid, steps in step_files.items():
        for step in steps:
            data = load_yaml(step)
            if is_webhook_step(data):
                exprs = [a.get("expression") for a in (data.get("runtime") or {}).get("assertions") or []]
                if "res.body.validation.ok" not in exprs:
                    errors.append(f"{uid}: {step.name} waits for a webhook but doesn't assert res.body.validation.ok")
                if "match=" not in data["http"].get("url", ""):
                    warnings.append(f"{uid}: {step.name} has no match= filter; any event of that type would pass")

    for fid, fd in findings.items():
        if fd["status"] not in FINDING_STATUSES:
            errors.append(f"{fid}: status {fd['status']!r} not one of {', '.join(FINDING_STATUSES)}")
        if not example_exists(fd["evidence"]):
            errors.append(f"{fid}: evidence {fd['evidence']!r} does not point to a saved example")
        if fd["severity"] and fd["severity"] not in SEVERITIES:
            errors.append(f"{fid}: severity {fd['severity']!r} not one of {', '.join(SEVERITIES)}")
        elif not fd["severity"]:
            warnings.append(f"{fid}: no severity, shown by its category's default "
                            f"(python3 scripts/ledger.py set {fid} severity=<{'|'.join(SEVERITIES)}>)")
    issues = index(read_ledger("issues"), "issue_id")
    op_ids = [o for o in ops if " " not in o and len(o) > 4]
    for iid, i in issues.items():
        if i["audience"] not in AUDIENCES:
            errors.append(f"{iid}: audience {i['audience']!r} not one of {', '.join(AUDIENCES)}")
        if i["status"] not in ISSUE_STATUSES:
            errors.append(f"{iid}: status {i['status']!r} not one of {', '.join(ISSUE_STATUSES)}")
        for field in ("title", "impact", "action"):
            if not i[field]:
                errors.append(f"{iid}: no {field}; the client report prints it")
            for hit in jargon(i[field], op_ids):
                warnings.append(f"{iid} {field} has {hit}")
    linked_rows = ([("finding", fid, f) for fid, f in findings.items()] + [("case", c["case_id"], c) for c in cases]
                   + [("flow", fl["uc_id"], fl) for fl in flows])
    for kind, rid, r in linked_rows:
        if r["issue"] and r["issue"] not in issues:
            errors.append(f"{rid}: issue {r['issue']!r} not in ledger/issues.csv")
        elif kind == "finding" and r["issue"] and issues[r["issue"]]["audience"] == "account":
            warnings.append(f"{rid}: a finding in account issue {r['issue']}; a feature not enabled on the account "
                            "is a blocked case, not a finding")
    unlinked = [fid for fid, f in findings.items() if f["status"] in ("open", "reported") and f["issue"] not in issues]
    if unlinked:
        warnings.append(f"{len(unlinked)} open findings are not in the client report yet ({', '.join(unlinked[:10])}"
                        f"{'...' if len(unlinked) > 10 else ''}): group them into issues with /client-report")

    for kid, k in known.items():
        if k["verdict"] not in VERDICTS:
            errors.append(f"{kid}: verdict {k['verdict']!r} not one of {', '.join(VERDICTS)}")
        if k["op_id"] not in ops and not k["op_id"].startswith("UC-") and "." not in k["op_id"]:
            warnings.append(f"{kid}: op_id {k['op_id']!r} is not in operations.csv (renamed in a new spec?)")

    for p in list(request_files()) + list((COLLECTION / "environments").glob("*.yml")) + [COLLECTION / "opencollection.yml"]:
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        for m in re.finditer(r"name:\s*(\S+)\s*\n\s*value:\s*\"?([^\"\n]+)\"?", text):
            name, value = m.group(1), m.group(2).strip()
            if SECRET_NAME.search(name) and "{{" not in value and SECRET_VALUE.match(value):
                errors.append(f"{p.relative_to(ROOT)}: {name} looks like a literal secret; use {{{{process.env.X}}}}")
    gitignore = (ROOT / ".gitignore").read_text() if (ROOT / ".gitignore").exists() else ""
    if ".env" not in gitignore:
        errors.append(".gitignore does not ignore .env files")

    # Counts written by hand in the report summary go stale; the generated line above it doesn't.
    report = ROOT / "reports" / "report.md"
    if report.exists():
        m = re.search(r"<!-- summary:start -->\n(.*?)\n<!-- summary:end -->", report.read_text(encoding="utf-8"), re.S)
        actual = {"case": {len(cases)},
                  "finding": {len(findings), sum(f["status"] not in ("wont-fix", "known") for f in findings.values()),
                              sum(f["status"] in ("open", "reported") for f in findings.values())},
                  "flow": {len(flows)}}
        for n, what in re.findall(r"\b(\d+)\s+(case|finding|flow)s?\b", m.group(1) if m else "", re.I):
            if int(n) not in actual[what.lower()]:
                warnings.append(f"reports/report.md summary says {n} {what}s, the ledger has "
                                f"{max(actual[what.lower()])}: drop the count (the line above it is generated)")
        for hit in jargon(m.group(1) if m else "", op_ids):
            warnings.append(f"reports/report.md summary has {hit}")

    uncovered = [o for o in ops if o not in {c["op_id"] for c in cases}]
    if uncovered:
        warnings.append(f"{len(uncovered)} operations have no cases yet")
    unapproved = [f["uc_id"] for f in flows if not f["approved"]]
    if unapproved:
        warnings.append(f"flows waiting for approval: {', '.join(unapproved)}")

    print(f"check: {len(errors)} errors, {len(warnings)} warnings")
    if "--quiet" not in sys.argv:
        for e in errors[:30]:
            print(f"  ERROR {e}")
        if len(errors) > 30:
            print(f"  ... {len(errors) - 30} more errors")
        for w in warnings:
            print(f"  warn  {w}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
