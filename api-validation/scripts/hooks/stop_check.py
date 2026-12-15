#!/usr/bin/env python3
"""Stop hook: run check.py and ask Claude to fix NEW errors before ending its turn.

It blocks only when the error list changed since the last time it blocked, so
known, accepted errors (e.g. a failure waiting for the person to classify it)
don't force an extra turn every time.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "results" / ".stop-check"


def main():
    event = json.load(sys.stdin)
    if event.get("stop_hook_active"):
        return
    if not (ROOT / "ledger" / "operations.csv").exists():
        return  # harness not initialized yet (Phase 0)
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "check.py")], capture_output=True, text=True, cwd=ROOT)
    if proc.returncode == 0:
        STATE.unlink(missing_ok=True)
        return
    digest = hashlib.sha1(proc.stdout.encode()).hexdigest()
    if STATE.exists() and STATE.read_text() == digest:
        return
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(digest)
    lines = proc.stdout.strip().splitlines()
    print("scripts/check.py found problems. Fix what you can now; for anything that needs the user "
          "(e.g. classifying a failure, approving a flow), tell them in one line.\n" + "\n".join(lines[:15]),
          file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main()
