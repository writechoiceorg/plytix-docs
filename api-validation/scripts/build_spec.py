#!/usr/bin/env python3
"""Build the working spec: baseline + supplements, with a tag per path resource.

Usage: python3 scripts/build_spec.py

Why: Plytix's spec tags every operation "v3", and the Dec 2026 supplements (reference/supplements/)
are separate files. The kit reads one spec, so this merges them (rules from
reference/supplements/manifest.yaml) and sets operation tags from the path resource.
reference/ is never edited; the result goes to work/openapi-merged.json, which
scripts/lib/common.py find_spec() prefers when it exists. Re-run it, then inventory.py,
whenever reference/ changes.
"""

import copy
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "reference"
OUT = ROOT / "work" / "openapi-merged.json"
VISIBILITY = ROOT / "docs" / "visibility.yaml"
METHODS = ("get", "put", "post", "delete", "patch", "options", "head", "trace")
DOC_KEYS = {"description", "summary", "title", "example", "examples", "operationId", "tags"}

# Path resource -> tag, when the first path segment isn't the right group.
TAG_OF = {
    "auth-context": "accounts", "users": "accounts", "memberships": "accounts",
    "is_alive": "health", "is_ready": "health", "metrics": "health",
    "bulk": "bulk",
}


def strip_docs(node, name_map=False):
    if isinstance(node, list):
        return [strip_docs(n) for n in node]
    if not isinstance(node, dict):
        return node
    out = {}
    for k, v in node.items():
        if not name_map and (k in DOC_KEYS or k.startswith("x-")):
            continue
        out[k] = strip_docs(v, not name_map and k in ("properties", "patternProperties", "$defs", "mapping"))
    return out


def tag_for(path):
    segs = [s for s in re.sub(r"^/api/v\d+", "", path).split("/") if s]
    while segs and segs[0] == "-":
        segs.pop(0)
    if not segs:
        return "misc"
    first = segs[0]
    if first.startswith("{"):  # e.g. /{action}/-/jobs/search: bulk jobs
        return "bulk" if "jobs" in path else "misc"
    return TAG_OF.get(first, first.replace("_", "-"))


def build(baseline=None):
    """Return (spec, merge log, dropped operations by status). spec.py reuses this to compare a new baseline."""
    spec = json.loads(Path(baseline or REF / "openapi-v3.json").read_text(encoding="utf-8"))
    manifest = yaml.safe_load((REF / "supplements" / "manifest.yaml").read_text(encoding="utf-8")) or {}
    problems = []
    log = []
    for name, entry in (manifest.get("supplements") or {}).items():
        doc = json.loads((REF / "supplements" / entry["file"]).read_text(encoding="utf-8"))
        prefix = entry.get("pathPrefix", "")
        policies = entry.get("operations") or {}
        for ctype, items in (doc.get("components") or {}).items():
            if ctype == "securitySchemes":
                continue
            target = spec.setdefault("components", {}).setdefault(ctype, {})
            for cname, value in (items or {}).items():
                if cname not in target:
                    target[cname] = copy.deepcopy(value)
                elif strip_docs(target[cname]) != strip_docs(value):
                    if (entry.get("components") or {}).get(f"{ctype}/{cname}") != "baseline":
                        problems.append(f"{name}: component {ctype}/{cname} differs from the baseline")
        for raw, item in (doc.get("paths") or {}).items():
            route = prefix + raw
            slot = spec["paths"].setdefault(route, {})
            for k, v in item.items():
                if k not in METHODS and k not in slot:
                    slot[k] = copy.deepcopy(v)
            for m in METHODS:
                if m not in item:
                    continue
                key = f"{m.upper()} {route}"
                op = copy.deepcopy(item[m])
                op.pop("security", None)
                if m not in slot:
                    slot[m] = op
                    log.append(f"added      {name}: {key}")
                elif policies.get(key) == "supplement":
                    slot[m] = op
                    log.append(f"overridden {name}: {key}")
                elif policies.get(key) == "baseline":
                    log.append(f"kept       {name}: {key}")
                else:
                    problems.append(f"{name}: baseline already has {key} and the manifest doesn't say which wins")
    if problems:
        sys.exit("merge problems:\n  " + "\n  ".join(problems))

    # Scope: only operations Plytix marks public are tested (docs/visibility.yaml).
    dropped = {}
    if VISIBILITY.exists():
        vis = (yaml.safe_load(VISIBILITY.read_text(encoding="utf-8")) or {}).get("operations") or {}
        for path in list(spec["paths"]):
            item = spec["paths"][path]
            for m in METHODS:
                if isinstance(item.get(m), dict):
                    status = vis.get(f"{m.upper()} {path}", "unclassified")
                    if status != "public":
                        del item[m]
                        dropped.setdefault(status, []).append(f"{m.upper()} {path}")
            if not any(m in item for m in METHODS):
                del spec["paths"][path]
    count = 0
    for path, item in spec["paths"].items():
        for m in METHODS:
            if isinstance(item.get(m), dict):
                item[m]["tags"] = [tag_for(path)]
                count += 1
    spec["tags"] = [{"name": t} for t in sorted({o["tags"][0] for i in spec["paths"].values()
                                                  for m, o in i.items() if m in METHODS})]
    return spec, log, dropped


def main():
    spec, log, dropped = build()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\n".join(log))
    for status, keys in sorted(dropped.items()):
        print(f"dropped {len(keys):3} {status}")
    count = sum(1 for i in spec["paths"].values() for m in i if m in METHODS)
    print(f"{OUT.relative_to(ROOT)}: {count} operations in {len(spec['tags'])} tags; "
          f"{sum(len(k) for k in dropped.values())} out of scope")


if __name__ == "__main__":
    main()
