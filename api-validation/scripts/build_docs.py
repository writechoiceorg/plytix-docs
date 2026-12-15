#!/usr/bin/env python3
"""Generate the READMEs and the client report from the ledger and the Bruno files.

Usage: python3 scripts/build_docs.py

Writes:
- collection/README.md                      index of tags and flows
- collection/endpoints/<TAG>/README.md      cases, status, notes, findings
- collection/flows/<UC>/README.md           the workflow, step by step: input for a docs guide
- webhooks/README.md                        webhook reference: each event, its fields, and whether
                                            every documented field was seen in a real captured event
- reports/report.md                         the client report: issues (ledger/issues.csv) grouped by who
                                            acts, in plain words; technical detail in an appendix
- reports/findings.md                       open findings by endpoint and parameter, most severe first,
                                            each with expected/actual, what the spec says and the real
                                            request and response; also rebuilt by run.sh and ledger.py
- reports/changes.md                        what each run and spec update changed (ledger/runs.csv)

Never edit these files by hand: notes belong in each request's `docs` field,
status in the ledger. In reports/report.md, only the block between
<!-- summary:start --> and <!-- summary:end --> is hand-written and kept.
"""

import json
import re
from collections import Counter

import yaml

from lib.common import (AUDIENCES, COLLECTION, CONTRACTS, DEFAULT_SEVERITY, ENDPOINTS, FLOWS, GENERATED_MARK, REPORTS, ROOT,
                        RUN_PASS, SEVERITIES, USECASES, WEBHOOKS, bruno_index, find_spec, flow_dir, index,
                        is_manual, is_webhook_step, load_spec, load_yaml, read_ledger, rel, request_name,
                        spec_node, today, wait_type)
from lib.webhook import field_paths, load_config, schema_paths, validate_schema

ICON = {"pass": "pass", "fail": "FAIL", "blocked": "blocked", "indeterminate": "indeterminate",
        "not-tested": "not tested", "": "not tested"}


ACTIVE = ("open", "reported")  # findings still waiting on someone; the rest is history


def severity_of(finding):
    return finding.get("severity") or DEFAULT_SEVERITY.get(finding["category"], "question")


def by_severity(finding):
    return (SEVERITIES.index(severity_of(finding)), finding["finding_id"])


def cell(text):
    return str(text or "").replace("|", "\\|").replace("\n", " ")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(GENERATED_MARK + "\n\n" + text.strip() + "\n", encoding="utf-8")


def usecase_sections(uc_id):
    files = sorted(USECASES.glob(f"{uc_id}-*.md")) + sorted(USECASES.glob(f"{uc_id}.md"))
    if not files:
        return {}
    sections, current = {}, None
    for line in files[0].read_text(encoding="utf-8").splitlines():
        m = re.match(r"^##\s+(.+)", line)
        if m:
            current = m.group(1).strip().lower()
            sections[current] = []
        elif current:
            sections[current].append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def vars_set(data):
    names = []
    for s in (data.get("runtime") or {}).get("scripts") or []:
        if s.get("type") == "after-response":
            names += re.findall(r"^[^/\n]*bru\.setVar\(\s*[\"']([^\"']+)", s.get("code", ""), re.M)
    return names


def vars_used(data):
    text = json.dumps(data.get("http") or {})
    return sorted(set(v for v in re.findall(r"\{\{([^}]+)\}\}", text)
                      if v != "base_url" and not v.startswith(("process.env", "$"))))


def last_pass(data):
    for e in reversed(data.get("examples") or []):
        if str(e.get("name", "")).startswith(RUN_PASS):
            return e
    return None


def trim_json(text, lines=25):
    rows = str(text).splitlines()
    return "\n".join(rows[:lines] + (["  ..."] if len(rows) > lines else []))


def tag_readmes(ops, cases, findings, tags):
    case_files, _ = bruno_index()
    for tag in tags.values():
        folder = ENDPOINTS / tag["folder"]
        if not folder.exists():
            continue
        tag_cases = [c for c in cases if c["case_id"].startswith(tag["tag_code"] + "-")]
        tag_ops = [o for o in ops.values() if o["tag_code"] == tag["tag_code"]]
        covered = {c["op_id"] for c in tag_cases}
        out = [f"# {tag['tag_code']}: {tag['tag']}", "",
               f"{len(tag_ops)} operations, {len(covered)} with cases. Status from `ledger/cases.csv`, "
               f"updated {today()}.", "",
               "| Case | Operation | Category | Status | Verified | Finding |", "| --- | --- | --- | --- | --- | --- |"]
        for c in tag_cases:
            op = ops.get(c["op_id"], {})
            status = ICON.get(c["status"], c["status"]) + (f" ({c['failure_category']})" if c["failure_category"] else "")
            out.append(f"| {c['case_id']} {cell(c['title'])} | `{op.get('method', '')} {op.get('path', '')}` | "
                       f"{c['category']} | {status} | {c['verified_on']} | {c['finding_id']} |")
        missing = [o for o in tag_ops if o["op_id"] not in covered]
        if missing:
            out += ["", "**Operations without cases:** " + ", ".join(f"`{o['method']} {o['path']}`" for o in missing)]
        notes = []
        for c in tag_cases:
            f = case_files.get(c["case_id"])
            docs = (load_yaml(f).get("docs") or "").strip() if f else ""
            if docs and "TODO" not in docs:
                notes += [f"### {c['case_id']} {c['title']}", "", docs, ""]
        if notes:
            out += ["", "## Notes", ""] + notes
        tag_findings = sorted((fd for fd in findings if fd["ref"].startswith(tag["tag_code"] + "-")
                               and fd["status"] != "known"), key=by_severity)
        if tag_findings:
            out += ["", "## Findings", ""]
            out += [f"- **{fd['finding_id']}** ({severity_of(fd)}, {fd['category']}, {fd['status']})"
                    f"{' on `' + fd['param'] + '`' if fd['param'] else ''}: {fd['summary']} "
                    f"Evidence: `{fd['evidence']}`" for fd in tag_findings]
        tag_known = [k for k in read_ledger("known") if ops.get(k["op_id"], {}).get("tag_code") == tag["tag_code"]]
        if tag_known:
            out += ["", "## Confirmed behaviors", "", "Already answered by the team; not raised as findings.", "",
                    "| ID | Operation | Parameter | Verdict | Behavior |", "| --- | --- | --- | --- | --- |"]
            out += [f"| {k['known_id']} | {k['op_id']} | {cell(k['param']) or '-'} | {k['verdict']} | {cell(k['behavior'])} |"
                    for k in tag_known]
        write(folder / "README.md", "\n".join(out))


def flow_readme(flow):
    folder = flow_dir(flow["uc_id"])
    if not folder:
        return
    uc = usecase_sections(flow["uc_id"])
    out = [f"# {flow['uc_id']}: {flow['title']}", "",
           f"Status: **{ICON.get(flow['status'], flow['status'])}** · automation: {flow['automation']} · "
           f"verified: {flow['verified_on'] or 'never'} · requested by: {flow['requested_by'] or 'n/a'} · "
           f"guide: {flow['guide_target'] or 'n/a'}", ""]
    for key in ("goal", "preconditions", "expected end state"):
        if uc.get(key):
            out += [f"## {key.capitalize()}", "", uc[key], ""]
    out += ["## Steps", ""]
    steps = sorted(folder.glob("Step *.yml"), key=lambda p: (load_yaml(p).get("info") or {}).get("seq", 0))
    for p in steps:
        data = load_yaml(p)
        http = data.get("http") or {}
        title = re.sub(r"^UC-\d{3} ", "", request_name(data))
        out += [f"### {title}" + (" (manual)" if is_manual(data) else ""), "",
                f"`{http.get('method', '')} {http.get('url', '')}`", ""]
        if (data.get("docs") or "").strip():
            out += [data["docs"].strip(), ""]
        used, kept = vars_used(data), vars_set(data)
        if used:
            out.append("Uses: " + ", ".join(f"`{v}`" for v in used) + "  ")
        if kept:
            out.append("Keeps for next steps: " + ", ".join(f"`{v}`" for v in kept) + "  ")
        checks = [f"`{a.get('expression')} {a.get('operator')} {a.get('value', '')}`".replace(" `", "`")
                  for a in (data.get("runtime") or {}).get("assertions") or []]
        if checks:
            out.append("Checks: " + ", ".join(checks))
        body = (http.get("body") or {}).get("data")
        if body:
            out += ["", "Request body:", "", "```json", trim_json(body), "```"]
        ex = last_pass(data)
        if ex:
            resp = ex.get("response") or {}
            out += ["", f"Response ({resp.get('status')}, saved {ex['name'].replace(RUN_PASS, '').strip()}):", ""]
            data_text = (resp.get("body") or {}).get("data")
            if data_text:
                out += ["```json", trim_json(data_text), "```"]
        out.append("")
    if uc.get("variations worth checking (optional)") or uc.get("variations worth checking"):
        out += ["## Variations requested", "", uc.get("variations worth checking (optional)") or uc.get("variations worth checking")]
    write(folder / "README.md", "\n".join(out))


def captured_payloads():
    """Real event bodies saved as examples in webhook wait steps, by event type."""
    found = {}
    for p in FLOWS.rglob("Step *.yml"):
        data = load_yaml(p)
        if not is_webhook_step(data):
            continue
        event_type = wait_type(data["http"].get("url"))
        for ex in data.get("examples") or []:
            raw = ((ex.get("response") or {}).get("body") or {}).get("data")
            try:
                body = (json.loads(raw).get("event") or {}).get("body")
            except (ValueError, AttributeError, TypeError):
                continue
            if isinstance(body, dict):
                found.setdefault(event_type, []).append((rel(p) + "#" + ex.get("name", ""), body))
    return found


def webhooks_readme(events, findings):
    if not events:
        return
    cfg = load_config()
    sig = cfg.get("signature") or {}
    payloads = captured_payloads()
    out = ["# Webhooks", "",
           f"{len(events)} event type{'s' if len(events) != 1 else ''}. Generated {today()} from `ledger/events.csv`, the contracts in "
           "`webhooks/contracts/` and the payloads captured during testing.", "",
           "**How to read the field tables:** *Seen* says whether the field appeared in at least one real event we "
           "captured. A documented field that was never seen is not proven; a field that was seen but is not "
           "documented is a docs gap.", ""]
    if sig.get("enabled"):
        out += ["## Verifying signatures", "",
                f"- Header: `{sig.get('header')}`, format `{sig.get('format')}`"
                + (f", timestamp in `{sig.get('timestamp_header')}`" if sig.get("timestamp_header") else ""),
                f"- Signed content: `{sig.get('signed_payload')}` (the raw request body, byte for byte)",
                f"- Algorithm: HMAC-{sig.get('algorithm', 'sha256').upper()}, {sig.get('encoding', 'hex')} encoded",
                (f"- Reject events older than {sig['tolerance_seconds']} seconds" if sig.get("tolerance_seconds") else ""),
                ""]
    out += ["| Event | Contract from | Status | Captured | Triggered by |", "| --- | --- | --- | --- | --- |"]
    for ev in events:
        out.append(f"| `{ev['event_type']}` | {ev['source']} | {ICON.get(ev['status'], ev['status'])} | "
                   f"{len(payloads.get(ev['event_type'], []))} | {ev['triggered_by']} |")
    for ev in events:
        et = ev["event_type"]
        out += ["", f"## `{et}`", ""]
        contract_file = CONTRACTS / f"{et}.schema.json"
        contract = json.loads(contract_file.read_text(encoding="utf-8")) if contract_file.exists() else None
        seen = payloads.get(et, [])
        if contract and contract.get("description"):
            out += [contract["description"], ""]
        if not contract:
            out += ["No contract yet: the payload below is all we know.", ""]
        else:
            seen_paths = set()
            for _, body in seen:
                seen_paths |= field_paths(body)
            documented = schema_paths(contract)
            out += ["| Field | Type | Required | Seen | Description |", "| --- | --- | --- | --- | --- |"]
            for path, meta in documented.items():
                mark = "yes" if path in seen_paths else ("**no**" if seen else "n/a")
                out.append(f"| `{path[2:]}` | {cell(meta['type'])} | {'yes' if meta['required'] else ''} | {mark} | "
                           f"{cell(meta['description'])} |")
            undocumented = sorted({u for _, body in seen for u in validate_schema(body, contract)[1]})
            never = [p[2:] for p in documented if seen and p not in seen_paths]
            if undocumented:
                out += ["", "**Seen but not documented:** " + ", ".join(f"`{u[2:]}`" for u in undocumented)]
            if never:
                out += ["", f"**Documented but never seen** in {len(seen)} captured event(s): "
                        + ", ".join(f"`{n}`" for n in never[:20])]
        if seen:
            source, body = seen[-1]
            out += ["", f"Example (captured, `{source}`):", "", "```json", trim_json(json.dumps(body, indent=2), 40), "```"]
        related = [f for f in findings if f["ref"] == et]
        if related:
            out += [""] + [f"- **{f['finding_id']}** ({f['category']}, {f['status']}): {f['summary']}" for f in related]
    write(WEBHOOKS / "README.md", "\n".join(out))


def collection_readme(ops, cases, flows, tags):
    counts = Counter(c["status"] or "not-tested" for c in cases)
    out = ["# Bruno collection", "",
           f"{len(ops)} operations · {len(cases)} cases (" + ", ".join(f"{v} {k}" for k, v in counts.items()) + ")"
           f" · {len(flows)} flows. Run from the project root with `scripts/run.sh`.", "",
           "## Endpoints", "", "| Tag | Folder | Operations | Cases |", "| --- | --- | --- | --- |"]
    for t in tags.values():
        n_ops = sum(1 for o in ops.values() if o["tag_code"] == t["tag_code"])
        n_cases = sum(1 for c in cases if c["case_id"].startswith(t["tag_code"] + "-"))
        out.append(f"| {t['tag_code']} | [{t['tag']}](endpoints/{t['folder']}/) | {n_ops} | {n_cases} |")
    if flows:
        out += ["", "## Use-case flows", "", "| ID | Use case | Status | Automation |", "| --- | --- | --- | --- |"]
        for f in flows:
            folder = flow_dir(f["uc_id"])
            link = f"[{cell(f['title'])}](flows/{folder.name}/)" if folder else cell(f["title"])
            out.append(f"| {f['uc_id']} | {link} | {ICON.get(f['status'], f['status'])} | {f['automation']} |")
    write(COLLECTION / "README.md", "\n".join(out))


AUDIENCE_HEADING = {
    "engineering": ("Needs a fix in the API", "The API does something wrong. Each item needs a change on your side."),
    "docs": ("Spec and documentation corrections",
             "The API works, but the spec or the docs describe it differently. Developers following them will "
             "write integrations that fail."),
    "account": ("Account setup needed to finish testing",
                "These are not problems with the API. The test account doesn't have these features enabled, so we "
                "couldn't test them yet."),
}
REVIEW_NOTE = ("<!-- Draft generated from ledger/issues.csv. Review before sending: read it as the client would, "
               "and check each issue against reports/findings.md. -->")


def client_name():
    first = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()[0] if (ROOT / "CLAUDE.md").exists() else ""
    m = re.match(r"# Project: (.+) API testing", first)
    return m.group(1) if m and m.group(1) != "<Client>" else ""


def tested_against():
    """The first environment's base URL host, for the report header (never a secret: it's a URL)."""
    for env in sorted((COLLECTION / "environments").glob("*.yml")):
        for var in load_yaml(env).get("variables") or []:
            value = str(var.get("value", ""))
            if var.get("name") in ("base_url", "baseUrl") and "{{" not in value:
                return env.stem, re.sub(r"^https?://", "", value).split("/")[0]
    return "", ""


def endpoint_label(row, ops, cases):
    """What the client sees for a finding, case or flow: method and path, or the use case title. Never our IDs."""
    if "ref" in row:  # a finding (cases also have a finding_id column)
        ref = row["ref"]
        case = next((c for c in cases if c["case_id"] == ref), None)
        if case:
            row = case
        elif ref.startswith("UC-"):
            row = next((f for f in read_ledger("flows") if f["uc_id"] == ref), {"uc_id": ref, "title": ref})
        else:
            return f"Webhook `{ref}`" if "." in ref else ref
    if "uc_id" in row:
        return f"Use case: {row['title']}"
    op = ops.get(row.get("op_id"))
    return f"`{op['method'].upper()} {op['path']}`" if op else row.get("op_id", "")


def issue_rank(items):
    """An issue is as urgent as its most severe finding; account issues have no findings and come last."""
    ranks = [SEVERITIES.index(severity_of(f)) for f in items if "ref" in f]
    return min(ranks) if ranks else len(SEVERITIES)


def client_report(ops=None, cases=None, flows=None, findings=None):
    """reports/report.md: what the client reads. Issues grouped by who acts, in plain words.

    Built from ledger/issues.csv. Findings and blocked cases reach the client only through an issue,
    so internal IDs, evidence paths, operationIds and our severity labels never appear in the body.
    Error codes and raw responses go to the appendix, where an engineer looks for them.
    """
    ops = ops if ops is not None else index(read_ledger("operations"), "op_id")
    cases = cases if cases is not None else read_ledger("cases")
    flows = flows if flows is not None else read_ledger("flows")
    findings = findings if findings is not None else read_ledger("findings")
    path = REPORTS / "report.md"
    summary = ("_Write the summary here: what was tested, the two or three things that matter most, and what "
               "happens next. Plain words, no counts (the line above is generated), no internal IDs._")
    if path.exists():
        m = re.search(r"<!-- summary:start -->\n(.*?)\n<!-- summary:end -->", path.read_text(encoding="utf-8"), re.S)
        if m:
            summary = m.group(1).strip()

    active = [f for f in findings if f["status"] in ACTIVE]
    waiting = [r for r in cases + flows if r["status"] in ("blocked", "indeterminate")]
    issues = [i for i in read_ledger("issues") if i["status"] == "open"]
    members = {i["issue_id"]: [r for r in active + waiting if r["issue"] == i["issue_id"]] for i in issues}
    # An issue whose findings were all fixed (or cases unblocked) has nothing left to tell the client.
    shown = sorted((i for i in issues if members[i["issue_id"]]),
                   key=lambda i: (AUDIENCES.index(i["audience"]), issue_rank(members[i["issue_id"]]), i["issue_id"]))
    known_ids = {i["issue_id"] for i in issues}
    unlinked = [f for f in active if f["issue"] not in known_ids]

    name = client_name()
    env, host = tested_against()
    tested_ops = {c["op_id"] for c in cases if c["status"] in ("pass", "fail")} & set(ops)
    by_aud = Counter(i["audience"] for i in shown)
    words = {"engineering": ("API fix", "API fixes"), "docs": ("spec or documentation correction",
             "spec or documentation corrections"), "account": ("account setup item", "account setup items")}
    found = [f"**{by_aud[a]} {words[a][by_aud[a] != 1]}**" for a in AUDIENCES if by_aud[a]]
    glance = (f"We tested **{len(tested_ops)} of {len(ops)} operations**"
              + (f" and **{sum(f['status'] in ('pass', 'fail') for f in flows)} end-to-end use cases**" if flows else "")
              + (f" against the {env} environment (`{host}`)" if host else "") + ". "
              + ("This report has " + (", ".join(found[:-1]) + " and " + found[-1] if len(found) > 1 else found[0])
                 + "." if found else "Nothing needs action from you."))
    out = [REVIEW_NOTE]
    if unlinked:
        out.append(f"<!-- {len(unlinked)} open findings are not in this report yet ("
                   + ", ".join(f["finding_id"] for f in unlinked[:15]) + "): group them into issues with /client-report. -->")
    out += ["", f"# {name + ' ' if name else ''}API test report", "",
            f"{today()}" + (f" · tested against `{host}`" if host else ""), "",
            "## Summary", "", glance, "", "<!-- summary:start -->", summary, "<!-- summary:end -->", ""]

    n = 0
    numbered = {}
    for audience in AUDIENCES:
        group = [i for i in shown if i["audience"] == audience]
        if not group:
            continue
        heading, intro = AUDIENCE_HEADING[audience]
        out += [f"## {heading}", "", intro, ""]
        for i in group:
            n += 1
            numbered[i["issue_id"]] = n
            items = members[i["issue_id"]]
            places = list(dict.fromkeys(endpoint_label(r, ops, cases) for r in items))
            out += [f"### {n}. {i['title']}", "", i["impact"], "", f"**What we need from you:** {i['action']}", ""]
            label = "Waiting on this" if audience == "account" else "Where it happens"
            if len(places) == 1:
                out += [f"**{label}:** {places[0]}", ""]
            else:
                out += [f"**{label}** ({len(places)}):", ""] + [f"- {p}" for p in places] + [""]

    clean = [o for o in sorted(tested_ops) if all(c["status"] == "pass" for c in cases if c["op_id"] == o)
             and not any(f["ref"] in {c["case_id"] for c in cases if c["op_id"] == o} for f in active)]
    passed_flows = [f for f in flows if f["status"] == "pass"]
    out += ["## What worked", "",
            f"**{len(clean)} of {len(tested_ops)} tested operations** behaved as the spec describes in every case we ran."]
    if passed_flows:
        out += ["", "These end-to-end use cases work as documented:", ""] + [f"- {f['title']}" for f in passed_flows]
    untested = len(ops) - len(tested_ops)
    if untested:
        out += ["", f"{untested} operations haven't been tested yet"
                + (" (some are waiting on the account setup above)." if by_aud["account"] else ".")]
    out.append("")

    detail = [i for i in shown if i["audience"] != "account"]
    if detail:
        out += ["## Appendix: technical detail", "",
                "For your engineers: one real request and response per place, from the test environment.", ""]
    for i in detail:
        out += [f"### {numbered[i['issue_id']]}. {i['title']}", ""]
        items = [f for f in members[i["issue_id"]] if "ref" in f]
        for f in items[:3]:
            out += [f"**{endpoint_label(f, ops, cases)}**" + (f", `{f['param']}`" if f["param"] else ""), ""]
            if f["expected"] or f["actual"]:
                out += [f"- Expected: {f['expected'] or '-'}", f"- Actual: {f['actual'] or '-'}", ""]
            _, example = load_example(f["evidence"])
            if example:
                req, res = example.get("request") or {}, example.get("response") or {}
                status = f"{res.get('status', '')} {res.get('statusText', '')}".strip()
                out += [f"Request `{str(req.get('method', '')).upper()} {req.get('url', '')}`", ""] + body_block(req)
                out += [f"Response `{status}`", ""] + body_block(res)
        if len(items) > 3:
            out += [f"The same behavior on {len(items) - 3} more of the places listed above.", ""]
    write(path, "\n".join(out))
    return path


CATEGORY_LABEL = {"api-defect": "API defect", "spec-mismatch": "Spec mismatch", "docs-gap": "Docs gap"}
SEVERITY_LABEL = {"blocker": "Blocker", "contradiction": "Contradiction", "question": "Question"}
SEVERITY_HELP = {"blocker": "can't be used, or errors on valid input",
                 "contradiction": "the spec says one thing, the API does another",
                 "question": "works, but the spec is incomplete or unclear"}


def load_example(evidence):
    """Return (file, example) for an evidence pointer 'path#example name'."""
    if "#" not in evidence:
        return None, None
    path, name = evidence.split("#", 1)
    file = ROOT / path
    if not file.exists():
        return None, None
    example = next((e for e in load_yaml(file).get("examples") or [] if e.get("name") == name), None)
    return file, example


def link(file, text=None):
    # Relative to reports/, in angle brackets because Bruno file names have spaces.
    target = "../" + rel(file)
    return f"[{text or rel(file)}](<{target}>)"


def where(finding, ops, cases):
    ref = finding["ref"]
    case = next((c for c in cases if c["case_id"] == ref), None)
    if case and case["op_id"] in ops:
        op = ops[case["op_id"]]
        return f"`{op['method'].upper()} {op['path']}` (case {ref}: {case['title']})"
    if ref.startswith("UC-"):
        return f"use case {ref}"
    return f"webhook `{ref}`" if "." in ref else ref


def body_block(part):
    body = (part or {}).get("body") or {}
    if not body.get("data"):
        return []
    data = body["data"]
    if body.get("type") == "json":
        try:
            parsed = json.loads(data)
        except ValueError:
            parsed = None
        # Webhook wait steps: the validation result is what explains the finding, not the raw event.
        if isinstance(parsed, dict) and isinstance(parsed.get("validation"), dict):
            validation = dict(parsed["validation"])
            validation["checks"] = [c for c in validation.get("checks") or [] if c.get("status") != "pass"]
            data = json.dumps({"validation": validation}, indent=2, ensure_ascii=False)
    lang = "json" if body.get("type") == "json" else ""
    return [f"```{lang}", trim_json(data, 20), "```", ""]


def endpoint_of(finding, ops, cases):
    """The heading a finding is grouped under: the operation, the use case or the webhook."""
    ref = finding["ref"]
    case = next((c for c in cases if c["case_id"] == ref), None)
    if case and case["op_id"] in ops:
        op = ops[case["op_id"]]
        return f"`{op['method'].upper()} {op['path']}`"
    if ref.startswith("UC-"):
        return f"Use case {ref}"
    return f"Webhook `{ref}`" if "." in ref else ref


def spec_excerpt(spec, pointer):
    node = spec_node(spec, pointer) if spec and pointer else None
    if node is None:
        return []
    text = yaml.safe_dump(node, sort_keys=False, allow_unicode=True, width=100).strip()
    return [f"**Spec says** (`{pointer}`)", "", "```yaml", trim_json(text, 12), "```", ""]


def findings_page(ops=None, cases=None, findings=None):
    """reports/findings.md: open findings by endpoint and parameter, most severe first.

    Rebuilt after each run and finding change. Each finding is readable on its own and says how to check it.
    """
    ops = ops if ops is not None else index(read_ledger("operations"), "op_id")
    cases = cases if cases is not None else read_ledger("cases")
    findings = findings if findings is not None else read_ledger("findings")
    path = REPORTS / "findings.md"
    active = sorted((f for f in findings if f["status"] in ACTIVE), key=by_severity)
    closed = [f for f in findings if f["status"] not in ACTIVE + ("known",)]
    known = read_ledger("known")
    counts = Counter(severity_of(f) for f in active)
    head = " · ".join(f"**{counts[s]} {SEVERITY_LABEL[s].lower()}{'s' if counts[s] != 1 else ''}**"
                      for s in SEVERITIES if counts[s]) or "**nothing open**"
    out = ["# Findings", "", f"Generated {today()} from `ledger/findings.csv`. Open: {head}."
           + (f" {len(known)} behaviors already confirmed by the team are not repeated here"
              " ([list](#confirmed-behaviors))." if known else ""), "",
           "Severity: " + "; ".join(f"**{SEVERITY_LABEL[s].lower()}**: {SEVERITY_HELP[s]}" for s in SEVERITIES) + ".",
           ""]
    if not findings and not known:
        out.append("No findings yet.")
        write(path, "\n".join(out))
        return path

    # One small table per endpoint, rows by parameter: the overview fits on one screen.
    groups = {}
    if active:
        out += ["## By endpoint", ""]
    for f in active:
        groups.setdefault(endpoint_of(f, ops, cases), []).append(f)
    for label, group in sorted(groups.items(), key=lambda g: (by_severity(g[1][0]), g[0])):
        out += [f"### {label}", "", "| Severity | Parameter | Problem | ID |", "| --- | --- | --- | --- |"]
        out += [f"| {SEVERITY_LABEL[severity_of(f)]} | {('`' + cell(f['param']) + '`') if f['param'] else '-'} "
                f"| {cell(f['summary'])} | [{f['finding_id']}](#{f['finding_id'].lower()}) |" for f in group]
        out.append("")

    spec = load_spec()[0] if find_spec() else None
    if active:
        out += ["## Details"]
    for f in active:
        file, example = load_example(f["evidence"])
        out += ["", f"### {f['finding_id']}", "",
                f"**{SEVERITY_LABEL[severity_of(f)]}** · {CATEGORY_LABEL.get(f['category'], f['category'])} · "
                f"{f['status']} · {where(f, ops, cases)}" + (f" · parameter `{f['param']}`" if f["param"] else "")
                + (f" · client report: {f['issue']}" if f["issue"] else " · not in the client report yet"), "",
                f["summary"], ""]
        if f["expected"] or f["actual"]:
            out += [f"- **Expected:** {f['expected'] or 'see summary'}", f"- **Actual:** {f['actual'] or 'see summary'}", ""]
        out += spec_excerpt(spec, f["spec_ref"])
        if example:
            req, res = example.get("request") or {}, example.get("response") or {}
            status = f"{res.get('status', '')} {res.get('statusText', '')}".strip()
            out += ["<details>", f"<summary>Request <code>{str(req.get('method', '')).upper()} {req.get('url', '')}</code>"
                    f" → response <code>{status}</code></summary>", "", "**Request**", ""] + body_block(req)
            out += ["**Response**", ""] + body_block(res) + ["</details>", ""]
            out += [f"**Check it:** open {link(file)} in Bruno, example `{example.get('name')}`; "
                    f"or re-run it: `scripts/run.sh finding:{f['finding_id']}`."]
        else:
            out.append(f"Evidence missing: `{f['evidence']}`")

    if closed:
        out += ["", "## Closed", "", "| ID | Status | Where | Problem |", "| --- | --- | --- | --- |"]
        out += [f"| {f['finding_id']} | {f['status']} | {endpoint_of(f, ops, cases)} | {cell(f['summary'])} |"
                for f in closed]
    if known:
        out += ["", "## Confirmed behaviors", "",
                "Answered once by the team (`ledger/known.csv`). New findings on the same parameter are refused.", "",
                "| ID | Operation | Parameter | Verdict | Behavior | Source |", "| --- | --- | --- | --- | --- | --- |"]
        out += [f"| {k['known_id']} | {k['op_id']} | {cell(k['param']) or '-'} | {k['verdict']} | {cell(k['behavior'])} "
                f"| {cell(k['source'])} |" for k in known]
    write(path, "\n".join(out))
    return path


def changes_page():
    """reports/changes.md: what each run and spec update did, newest first."""
    runs = read_ledger("runs")
    out = ["# Changes", "", f"Generated {today()} from `ledger/runs.csv`: one line per run or spec update, newest first.", ""]
    if not runs:
        out.append("Nothing has run yet.")
    else:
        out += ["| When | What | Target | Result |", "| --- | --- | --- | --- |"]
        out += [f"| {r['run_at']} | {r['kind']} | {cell(r['target'])} | {cell(r['summary'])} |" for r in reversed(runs[-200:])]
    write(REPORTS / "changes.md", "\n".join(out))


def main():
    ops = index(read_ledger("operations"), "op_id")
    cases = read_ledger("cases")
    flows = read_ledger("flows")
    findings = read_ledger("findings")
    findings_page(ops, cases, findings)
    tags = index(read_ledger("tags"), "tag")
    tag_readmes(ops, cases, findings, tags)
    for f in flows:
        flow_readme(f)
    collection_readme(ops, cases, flows, tags)
    events = read_ledger("events")
    webhooks_readme(events, findings)
    client_report(ops, cases, flows, findings)
    changes_page()
    n_tags = sum(1 for t in tags.values() if (ENDPOINTS / t["folder"]).exists())
    print(f"built: collection/README.md, {n_tags} tag READMEs, {len(flows)} flow READMEs, "
          + ("webhooks/README.md, " if events else "") + rel(REPORTS / "report.md") + ", "
          + rel(REPORTS / "findings.md") + ", " + rel(REPORTS / "changes.md"))


if __name__ == "__main__":
    main()
