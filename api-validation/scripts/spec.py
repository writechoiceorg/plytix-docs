#!/usr/bin/env python3
"""Check the client's spec source for changes, and pull a new version in.

Usage:
  python3 scripts/spec.py check   fetch the source, say what changed per operation; replaces nothing
  python3 scripts/spec.py pull    same, then replace the spec in reference/ and run inventory.py

The source is set in docs/spec-source.yml (url: or path:). After a pull, the cases of changed
operations are stale, and `scripts/run.sh todo` re-runs only those. inventory.py logs each spec
change in ledger/runs.csv, shown in reports/changes.md.
"""

import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from lib.common import (REFERENCE, RESULTS, ROOT, find_spec, iter_operations, load_spec, load_yaml, op_hash,
                        op_id_for, rel)

SOURCE = ROOT / "docs" / "spec-source.yml"


def fetch():
    cfg = load_yaml(SOURCE) if SOURCE.exists() else {}
    url, path = (cfg.get("url") or "").strip(), (cfg.get("path") or "").strip()
    if not url and not path:
        sys.exit(f"No spec source: set url: or path: in {rel(SOURCE)}")
    RESULTS.mkdir(exist_ok=True)
    name = Path(url.split("?", 1)[0] if url else path).name or "spec"
    if Path(name).suffix.lower() not in (".json", ".yaml", ".yml"):
        name += ".json"
    dest = RESULTS / f"spec-{datetime.now():%Y-%m-%dT%H%M%S}-{name}"
    if url:
        done = subprocess.run(["curl", "-sfL", "--max-time", "60", "-o", str(dest), url])
        if done.returncode != 0:
            sys.exit(f"could not download {url} (curl exit {done.returncode})")
    else:
        src = Path(path).expanduser()
        src = src if src.is_absolute() else ROOT / src
        if not src.exists():
            sys.exit(f"spec source {src} does not exist")
        shutil.copyfile(src, dest)
    text = dest.read_text(encoding="utf-8", errors="ignore").lstrip()
    if dest.suffix.lower() == ".json" and not text.startswith("{"):
        dest = dest.rename(dest.with_suffix(".yaml"))  # a URL without an extension that serves YAML
    return dest, url or path


def operations(spec):
    return {op_id_for(p, m, op): op_hash(spec, op, shared) for p, m, op, shared in iter_operations(spec)}


def compare(new_path):
    # Local change: the new baseline goes through the same merge and scope as the working spec.
    from build_spec import build
    new_spec = build(new_path)[0]
    current = find_spec()
    old_spec = load_spec(current)[0] if current else {}
    old, new = operations(old_spec), operations(new_spec)
    diff = {"new": sorted(set(new) - set(old)), "removed": sorted(set(old) - set(new)),
            "changed": sorted(o for o in new if o in old and old[o] != new[o])}
    versions = ((old_spec.get("info") or {}).get("version"), (new_spec.get("info") or {}).get("version"))
    return diff, versions, current


def describe(diff, versions):
    parts = [f"{len(v)} {k}" for k, v in diff.items() if v]
    head = ", ".join(parts) if parts else "no operation changed"
    if versions[0] != versions[1]:
        head += f" (version {versions[0]} → {versions[1]})"
    return head


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("check", "pull"):
        sys.exit(__doc__)
    fetched, source = fetch()
    diff, versions, current = compare(fetched)
    summary = describe(diff, versions)
    print(f"{source}: {summary}")
    for kind, items in diff.items():
        if items:
            print(f"  {kind}: " + ", ".join(items[:15]) + (" ..." if len(items) > 15 else ""))
    baseline = REFERENCE / "openapi-v3.json"
    same_bytes = baseline.exists() and baseline.read_bytes() == fetched.read_bytes()
    if sys.argv[1] == "check":
        if any(diff.values()) or not same_bytes:
            print("next: python3 scripts/spec.py pull")
        return
    if same_bytes:
        print("the spec in reference/ is already this version: nothing to pull")
        return
    shutil.copyfile(fetched, baseline)
    print(f"replaced {rel(baseline)} from {source}")
    if subprocess.run([sys.executable, str(ROOT / "scripts" / "build_spec.py")]).returncode:
        sys.exit(1)
    sys.exit(subprocess.run([sys.executable, str(ROOT / "scripts" / "inventory.py")]).returncode)


if __name__ == "__main__":
    main()
