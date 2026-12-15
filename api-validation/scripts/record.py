#!/usr/bin/env python3
"""Turn a Bruno JSON report into ledger updates and saved examples.

Usage: python3 scripts/record.py results/<run>.json   (run.sh calls this for you)

For every request in the run:
- saves the real request and response as a Bruno example ("run pass <date time>"
  or "run fail <date time>") in the request file, so nothing has to be re-run to
  show evidence later. Only the latest pass and the last 3 failures are kept,
  plus any example a finding points to;
- updates the case row in ledger/cases.csv, or the flow row in ledger/flows.csv;
- appends one line to ledger/runs.csv (shown in reports/changes.md).
Prints a short summary: what changed (first runs, status changes, what was skipped as already
proven), whether each open finding that ran still reproduces, and one line per failure.
"""

import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from lib.common import (COLLECTION, CONTRACTS, RUN_FAIL, RUN_PASS, classify_name, dump_yaml, flow_dir,
                        index, is_manual, is_webhook_step, load_yaml, log_run, read_ledger, rel, request_hash,
                        request_name, today, wait_type, write_ledger)

KEEP_FAILS = 3  # failure examples kept per request (besides those a finding points to)
SECRET_KEY = re.compile(r"(secret|password|passwd|token|api[_-]?key|authorization|credential)", re.I)


def redact(value):
    if isinstance(value, dict):
        return {k: ("{{redacted}}" if SECRET_KEY.search(str(k)) and isinstance(v, (str, int)) else redact(v))
                for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value


def as_body(data):
    if data is None or data == "":
        return None
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except ValueError:
            return {"type": "text", "data": data}
    return {"type": "json", "data": json.dumps(redact(data), indent=2, ensure_ascii=False)}


def checks(result):
    for key in ("assertionResults", "testResults", "preRequestTestResults", "postResponseTestResults"):
        for item in result.get(key) or []:
            yield item


def webhook_reason(result):
    """For webhook wait steps, explain the failure with the validator's own words."""
    data = (result.get("response") or {}).get("data")
    if not isinstance(data, dict):
        return ""
    if data.get("hint"):
        arrived = ", ".join(f"{a.get('type')}" for a in data.get("arrived") or []) or "none"
        return f"no matching webhook in {data.get('timeout_s')}s ({data['hint']}; arrived: {arrived})"
    failures = (data.get("validation") or {}).get("failures") or []
    return "; ".join(failures[:3])


def outcome(result):
    """Bruno marks a request 'pass' even when an assertion fails, so look at every check."""
    reason = webhook_reason(result)
    response = result.get("response") or {}
    data = response.get("data") if isinstance(response.get("data"), dict) else {}
    if reason and (response.get("status") != 200 or not (data.get("validation") or {}).get("ok", True)):
        return False, reason[:300]
    if result.get("error"):
        return False, str(result["error"])[:160]
    if (result.get("response") or {}).get("status") in (None, "", 0):
        return False, "no response"
    for item in checks(result):
        if item.get("status") != "pass":
            what = f"{item.get('lhsExpr', '')} {item.get('rhsExpr', '')}".strip() or item.get("description", "test")
            return False, f"{what}: {item.get('error', 'failed')}"[:200]
    if not any(True for _ in checks(result)):
        return False, "no assertions in this request: add at least one"
    return True, ""


def save_example(path, data, result, passed, protected=frozenset()):
    prefix = RUN_PASS if passed else RUN_FAIL
    name = f"{prefix} {datetime.now():%Y-%m-%d %H:%M:%S}"
    req, res = result.get("request") or {}, result.get("response") or {}
    http = data.get("http") or {}
    example_req = {"url": req.get("url", http.get("url", "")), "method": req.get("method", http.get("method", ""))}
    if http.get("headers"):
        example_req["headers"] = http["headers"]  # templated values only, never resolved secrets
    body = as_body(req.get("data"))
    if body:
        example_req["body"] = body
    content_type = (res.get("headers") or {}).get("content-type")
    example_res = {"status": res.get("status"), "statusText": res.get("statusText", "")}
    if content_type:
        example_res["headers"] = [{"name": "content-type", "value": content_type}]
    body = as_body(res.get("data"))
    if body:
        example_res["body"] = body
    # Keep the latest pass, the last few failures (several can happen in one day), and anything
    # a finding uses as evidence. Other automatic examples are dropped.
    examples = [e for e in data.get("examples") or [] if e.get("name") != name]
    auto = [e for e in examples if str(e.get("name", "")).startswith(prefix)
            and f"{rel(path)}#{e.get('name')}" not in protected]
    keep_auto = auto[-(KEEP_FAILS - 1):] if not passed and KEEP_FAILS > 1 else []
    kept = [e for e in examples if e not in auto or any(e is k for k in keep_auto)]
    data["examples"] = kept + [{"name": name, "request": example_req, "response": example_res}]
    dump_yaml(data, path)
    return f"{rel(path)}#{name}"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    report = Path(sys.argv[1])
    iterations = json.loads(report.read_text(encoding="utf-8"))
    if isinstance(iterations, dict):
        iterations = [iterations]

    cases = read_ledger("cases")
    case_by_id = index(cases, "case_id")
    before = {c["case_id"]: c["status"] or "not-tested" for c in cases}
    ran = set()
    ops = index(read_ledger("operations"), "op_id")
    flows = read_ledger("flows")
    flow_by_id = index(flows, "uc_id")
    open_flow_findings = {}
    protected = frozenset(f["evidence"] for f in read_ledger("findings"))
    for f in read_ledger("findings"):
        if f["ref"].startswith("UC-") and f["status"] in ("open", "reported"):
            open_flow_findings[f["ref"]] = (open_flow_findings.get(f["ref"], "") + " " + f["finding_id"]).strip()

    events = read_ledger("events")
    event_by_type = index(events, "event_type")
    total = passed_count = 0
    failures, untracked, flow_runs, webhook_notes = [], [], {}, []
    sent_now = {}  # file -> fingerprint of what it sent in this run
    for it in iterations:
        for result in it.get("results") or []:
            path = COLLECTION / (result.get("test") or {}).get("filename", "")
            if not path.exists():
                continue
            data = load_yaml(path)
            name = request_name(data)
            kind = classify_name(name)
            ok, reason = outcome(result)
            total += 1
            passed_count += ok
            sent_now[rel(path)] = request_hash(data)
            evidence = save_example(path, data, result, ok, protected)
            if kind[0] == "case":
                ran.add(kind[1])
                row = case_by_id.get(kind[1])
                if row is None:
                    row = {"case_id": kind[1], "note": "added by record.py: set op_id and category"}
                    cases.append(row)
                    case_by_id[kind[1]] = row
                row["status"] = "pass" if ok else "fail"
                row["verified_on"] = today()
                row["evidence"] = evidence
                if ok:
                    row["failure_category"] = ""
                if row.get("op_id") in ops:
                    row["spec_hash"] = ops[row["op_id"]]["spec_hash"]
            elif kind[0] == "step":
                flow_runs.setdefault(kind[1], []).append((kind[2], ok))
                if is_webhook_step(data):
                    event_type = wait_type((data.get("http") or {}).get("url"))
                    row = event_by_type.get(event_type)
                    if row is None:
                        contract = CONTRACTS / f"{event_type}.schema.json"
                        row = {"event_type": event_type, "source": "none", "status": "not-tested",
                               "contract": rel(contract) if contract.exists() else ""}
                        events.append(row)
                        event_by_type[event_type] = row
                    row["status"] = "pass" if ok else "fail"
                    row["verified_on"] = today()
                    row["evidence"] = evidence
                    row["triggered_by"] = ", ".join(sorted(set(filter(None, row.get("triggered_by", "").split(", ") + [kind[1]]))))
                    if ok:
                        row["failure_category"] = ""
                    body = (result.get("response") or {}).get("data") or {}
                    for warning in (body.get("validation") or {}).get("warnings") or []:
                        webhook_notes.append(f"WARN {name} ({event_type}): {warning}"[:300])
            else:
                untracked.append(rel(path))
            if not ok:
                label = ""
                if kind[0] == "case" and case_by_id[kind[1]].get("failure_category"):
                    row = case_by_id[kind[1]]
                    label = f" (known: {row['failure_category']} {row.get('finding_id', '')})".replace(" )", ")")
                elif kind[0] == "step" and is_webhook_step(data) and \
                        (event_by_type.get(wait_type(data["http"].get("url"))) or {}).get("failure_category"):
                    row = event_by_type[wait_type(data["http"].get("url"))]
                    label = f" (known: {row['failure_category']} {row.get('finding_id', '')})".replace(" )", ")")
                elif kind[0] == "step" and kind[1] in open_flow_findings:
                    label = f" (known: {open_flow_findings[kind[1]]})"
                failures.append(f"FAIL {name}{label}: {reason}")

    flow_lines = []
    for uc_id, steps in sorted(flow_runs.items()):
        folder = flow_dir(uc_id)
        expected = [p for p in folder.glob("Step *.yml") if not is_manual(load_yaml(p))] if folder else []
        n_pass = sum(ok for _, ok in steps)
        row = flow_by_id.get(uc_id)
        if row is None:
            row = {"uc_id": uc_id, "title": folder.name if folder else uc_id, "automation": "full",
                   "note": "added by record.py: no usecases/ request found"}
            flows.append(row)
            flow_by_id[uc_id] = row
        if n_pass < len(steps):
            row["status"] = "fail"
        elif len(steps) >= len(expected):
            row["status"] = "pass"
        row["verified_on"] = today()
        row["steps"] = str(len(list(folder.glob("Step *.yml")))) if folder else row.get("steps", "")
        flow_lines.append(f"FLOW {uc_id}: {n_pass}/{len(expected)} automated steps passed -> {row.get('status')}")

    write_ledger("cases", cases)
    write_ledger("flows", flows)
    if events:
        write_ledger("events", events)

    # What this run changed, so a re-run that had little to do says so instead of looking like nothing happened.
    first = sorted(c for c in ran if before.get(c, "not-tested") == "not-tested")
    moved = Counter(f"{before[c]}→{case_by_id[c]['status']}" for c in ran
                    if before.get(c, "not-tested") != "not-tested" and before[c] != case_by_id[c]["status"])
    same = Counter(case_by_id[c]["status"] for c in ran
                   if before.get(c, "not-tested") == case_by_id[c]["status"] != "not-tested")
    proven = [c for c in cases if c["case_id"] not in ran and c["status"] == "pass"]
    target = os.environ.get("RUN_TARGET", rel(report))
    changes = []
    if first:
        changes.append(f"{len(first)} new case{'s' if len(first) != 1 else ''} ({', '.join(first[:6])}"
                       + (" ..." if len(first) > 6 else "") + ")")
    changes += [f"{n} {k}" for k, n in sorted(moved.items())]
    if same:
        changes.append(", ".join(f"{n} still {k}" for k, n in sorted(same.items())))
    if target == "todo" and proven:
        # The answer to "did it do anything?": the rest was already proven and needs no re-run.
        changes.append(f"skipped {len(proven)} already proven (last on {max(c['verified_on'] for c in proven)})")
    summary = f"{total} requests, {passed_count} pass, {total - passed_count} fail"
    print(f"{rel(report)}: {summary}")
    if changes:
        print("changed: " + " · ".join(changes))

    # Open findings whose request ran: does the problem still happen? A pass only counts as "fixed"
    # when the request sent the same thing as when the finding was seen. A flow often changes its
    # input to get past a problem; that pass says nothing about the finding.
    still, gone, changed_input, unsure = [], [], [], []
    flow_status = {uc: all(ok for _, ok in steps) for uc, steps in flow_runs.items()}
    all_findings, backfilled = read_ledger("findings"), False
    for f in all_findings:
        if f["status"] not in ("open", "reported"):
            continue
        if f["ref"] in ran:
            ok = case_by_id[f["ref"]]["status"] == "pass"
        elif f["ref"] in flow_status:
            ok = flow_status[f["ref"]]
        else:
            continue
        # A docs gap on a passing request is still true when it passes, so only failures can "go away".
        if ok and (f["ref"] not in ran or before.get(f["ref"]) == "fail"):
            sent = sent_now.get(f["evidence"].split("#", 1)[0])
            if not f["request_hash"] or sent is None:
                unsure.append(f["finding_id"])
            elif sent != f["request_hash"]:
                changed_input.append(f["finding_id"])
            else:
                gone.append(f["finding_id"])
        elif not ok:
            still.append(f["finding_id"])
            sent = sent_now.get(f["evidence"].split("#", 1)[0])
            if not f["request_hash"] and sent and f["ref"] in ran:  # a case, not a whole flow
                # An older finding that still reproduces: this request is one that shows it.
                f["request_hash"], backfilled = sent, True
    if backfilled:
        write_ledger("findings", all_findings)
    if still:
        print(f"still reproduces: {', '.join(still[:15])}")
    if gone:
        print(f"no longer reproduces (same request, passes now): {', '.join(gone)}. If the client fixed it: "
              f"python3 scripts/ledger.py set {gone[0] if len(gone) == 1 else 'F-NNN'} status=resolved")
    if changed_input:
        print(f"passes with a different request than the finding's evidence: {', '.join(changed_input)}. "
              "Not a fix, keep them open; the original request is the F-NNN example in Bruno")
    if unsure:
        print(f"passes now, but this run can't show it's the same request as the evidence: {', '.join(unsure)}. "
              "Compare with the F-NNN example in Bruno before marking any resolved")
    for line in flow_lines + failures[:25] + webhook_notes[:10]:
        print(line)
    log_run("run", target,
            "; ".join([summary] + changes + ([f"no longer reproduces: {', '.join(gone)}"] if gone else [])))
    if len(failures) > 25:
        print(f"... {len(failures) - 25} more failures (see ledger/cases.csv)")
    if untracked:
        print(f"untracked (name has no case or step ID): {', '.join(untracked[:5])}")
    new_failures = [f for f in failures if "(known:" not in f]
    failed_events = sorted({e["event_type"] for e in events if e.get("status") == "fail" and not e.get("failure_category")})
    if failed_events:
        print(f"next: classify webhook failures: python3 scripts/ledger.py set <event.type> failure_category=<category>; "
              f"API at fault: ledger.py finding --ref <event.type> ... ({', '.join(failed_events)})")
    if any(f.startswith("FAIL UC-") for f in new_failures):
        print("next: diagnose failed flow steps; if the API is at fault: python3 scripts/ledger.py finding --ref UC-NNN "
              "--step N --category <category> --summary '...'")
    if any(not f.startswith("FAIL UC-") for f in new_failures):
        print("next: classify each failed case: python3 scripts/ledger.py set <CASE_ID> failure_category=<category>")


if __name__ == "__main__":
    main()
