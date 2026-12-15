#!/usr/bin/env python3
"""Where the project stands, in about 15 lines. Start every session with this.

Usage:
  python3 scripts/status.py            overview by tag, flows, findings
  python3 scripts/status.py --todo     what needs running, and why
  python3 scripts/status.py --tag PET  limit to one tag
  python3 scripts/status.py --paths    runnable todo paths (used by run.sh todo)
  python3 scripts/status.py --known --tag PET   behaviors the team already confirmed: read before planning cases
  python3 scripts/status.py --finding F-004     the path that reproduces a finding (used by run.sh finding:F-004)

"todo" means: not tested, failed for a reason we can fix (unclassified,
test-defect, environment), stale (the spec changed for that operation), or
linked to a finding the client marked resolved. Known failures waiting on the
client are not re-run. Passing cases are proven by their saved
example and are not re-run unless someone asks for a regression.
"""

import argparse
import sys
from collections import Counter

from lib.common import COLLECTION, DEFAULT_SEVERITY, ROOT, bruno_index, flow_dir, has_browser_steps, index, read_ledger, rel


def stale(case, ops):
    op = ops.get(case["op_id"])
    return bool(op and case["status"] == "pass" and case["spec_hash"] and case["spec_hash"] != op["spec_hash"])


def todo_reason(case, ops, findings):
    if case["status"] in ("not-tested", ""):
        return "not-tested"
    if case["status"] == "fail":
        finding = findings.get(case["finding_id"])
        if case["failure_category"] in ("", "test-defect", "environment"):
            return "fail" if case["failure_category"] else "fail, not classified"
        if finding and finding["status"] == "resolved":
            return f"client says {finding['finding_id']} is fixed"
        return None  # known failure: waits for the client, no point re-running
    if stale(case, ops):
        return "stale (spec changed)"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--todo", action="store_true")
    ap.add_argument("--paths", action="store_true")
    ap.add_argument("--auto-flows", action="store_true", help="flow folders run.sh can run alone (no browser steps)")
    ap.add_argument("--tag")
    ap.add_argument("--known", action="store_true")
    ap.add_argument("--finding")
    args = ap.parse_args()

    if args.finding:
        finding = next((f for f in read_ledger("findings") if f["finding_id"] == args.finding), None)
        if finding is None:
            sys.exit(f"{args.finding} not found in ledger/findings.csv")
        if finding["ref"].startswith("UC-"):
            # A flow step depends on the steps before it: re-check the whole flow.
            target = flow_dir(finding["ref"])
        else:
            target = ROOT / finding["evidence"].split("#", 1)[0] if finding["evidence"] else None
        if not target or not target.exists():
            sys.exit(f"{args.finding}: no file to run (evidence {finding['evidence']!r})")
        print(target.relative_to(COLLECTION).as_posix())
        return

    ops = index(read_ledger("operations"), "op_id")
    if args.known:
        known = [k for k in read_ledger("known") if not args.tag or ops.get(k["op_id"], {}).get("tag_code") == args.tag]
        for k in known:
            print(f"{k['known_id']} {k['op_id']} {k['param'] or '-'}: {k['verdict']}, {k['behavior']}")
        print(f"{len(known)} confirmed behaviors" + (f" for {args.tag}" if args.tag else "")
              + (": don't raise findings on these, and assert them as they are" if known else ""))
        return
    cases = read_ledger("cases")
    flows = read_ledger("flows")
    findings = read_ledger("findings")
    if args.auto_flows:
        for fl in flows:
            folder = flow_dir(fl["uc_id"])
            if folder and not has_browser_steps(folder):
                print(folder.relative_to(COLLECTION).as_posix())
        return
    finding_by_id = index(findings, "finding_id")
    if args.tag:
        ops = {k: v for k, v in ops.items() if v["tag_code"] == args.tag}
        cases = [c for c in cases if c["case_id"].startswith(args.tag + "-")]

    if args.todo or args.paths:
        case_files, _ = bruno_index()
        lines, paths = [], []
        for c in cases:
            reason = todo_reason(c, ops, finding_by_id)
            if reason:
                f = case_files.get(c["case_id"])
                lines.append(f"case {c['case_id']:<16} {reason:<22} {rel(f) if f else 'NO FILE'}")
                if f:
                    paths.append(f.relative_to(COLLECTION).as_posix())
        for fl in flows if not args.tag else []:
            if fl["status"] != "pass":
                folder = flow_dir(fl["uc_id"])
                ready = fl["approved"] and folder and fl["steps"] not in ("", "0")
                why = fl["status"] if ready else ("not approved" if not fl["approved"] else "no steps yet")
                browser = ready and has_browser_steps(folder)
                lines.append(f"flow {fl['uc_id']:<16} {why:<22} "
                             + (f"needs a person: python3 scripts/browser.py {fl['uc_id']}" if browser
                                else rel(folder) if folder else "NO FOLDER"))
                if ready and not browser:
                    paths.append(folder.relative_to(COLLECTION).as_posix())
        if args.paths:
            print("\n".join(paths))
            return
        for line in lines[:40]:
            print(line)
        if len(lines) > 40:
            print(f"... {len(lines) - 40} more (use --tag to narrow)")
        blocked = [c["case_id"] for c in cases if c["status"] in ("blocked", "indeterminate")]
        if blocked:
            print(f"needs a decision, not a re-run ({len(blocked)}): {', '.join(blocked[:10])}")
        if not lines:
            print("nothing to run: every case and approved flow is proven")
        return

    runs = read_ledger("runs")
    last_run = next((r for r in reversed(runs) if r["kind"] == "run"), None)
    last_spec = next((r for r in reversed(runs) if r["kind"] == "spec"), None)
    if last_run:
        print(f"last run {last_run['run_at']} ({last_run['target']}): {last_run['summary']}")
    if last_spec:
        print(f"last spec update {last_spec['run_at']}: {last_spec['summary']}")
    covered = {c["op_id"] for c in cases}
    print(f"{len(ops)} operations, {len(covered & set(ops))} with cases, {len(cases)} cases")
    print(f"{'TAG':<8}{'ops':>5}{'cov':>5}{'pass':>6}{'fail':>6}{'block':>6}{'indet':>6}{'todo':>6}{'stale':>6}")
    by_tag = {}
    for op in ops.values():
        by_tag.setdefault(op["tag_code"], {"ops": 0, "cov": 0, "c": Counter()})
        by_tag[op["tag_code"]]["ops"] += 1
        by_tag[op["tag_code"]]["cov"] += op["op_id"] in covered
    for c in cases:
        tag = ops.get(c["op_id"], {}).get("tag_code") or c["case_id"].split("-")[0]
        bucket = by_tag.setdefault(tag, {"ops": 0, "cov": 0, "c": Counter()})["c"]
        bucket[c["status"] or "not-tested"] += 1
        bucket["stale"] += stale(c, ops)
    for tag, t in sorted(by_tag.items()):
        c = t["c"]
        print(f"{tag:<8}{t['ops']:>5}{t['cov']:>5}{c['pass']:>6}{c['fail']:>6}{c['blocked']:>6}"
              f"{c['indeterminate']:>6}{c['not-tested']:>6}{c['stale']:>6}")
    if flows and not args.tag:
        fc = Counter(f["status"] or "not-tested" for f in flows)
        approved = sum(1 for f in flows if f["approved"])
        print(f"flows: {len(flows)} ({', '.join(f'{v} {k}' for k, v in fc.items())}), {approved} approved")
    events = read_ledger("events")
    if events and not args.tag:
        ec = Counter(e["status"] or "not-tested" for e in events)
        sc = Counter(e["source"] for e in events)
        print(f"webhooks: {len(events)} event types ({', '.join(f'{v} {k}' for k, v in ec.items())}); "
              f"contracts: {', '.join(f'{v} {k}' for k, v in sc.items())}")
    if findings:
        fc = Counter(f["status"] for f in findings)
        sev = Counter(f["severity"] or DEFAULT_SEVERITY.get(f["category"], "question") for f in findings if f["status"] in ("open", "reported"))
        print(f"findings: {', '.join(f'{v} {k}' for k, v in fc.items())}"
              + (f" · open by severity: {', '.join(f'{v} {k}' for k, v in sev.most_common())}" if sev else ""))
    unclassified = [c["case_id"] for c in cases if c["status"] == "fail" and not c["failure_category"]]
    if unclassified:
        print(f"fails without a category ({len(unclassified)}): {', '.join(unclassified[:8])}")
    print("next: python3 scripts/status.py --todo")


if __name__ == "__main__":
    main()
