#!/usr/bin/env python3
"""Setup checklist: what is ready and the one next step. Used by /kickoff.

Usage: python3 scripts/doctor.py

Never prints secret values, only the names of variables that are still empty.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def env_names(path):
    names = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*([A-Z][A-Z0-9_]*)\s*=\s*(.*)$", line)
        if m:
            names[m.group(1)] = m.group(2).strip().strip("\"'")
    return names


def git(*args):
    """stdout of a git command run in this folder, or None if it failed."""
    try:
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    except FileNotFoundError:
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def inside_repo():
    return git("rev-parse", "--is-inside-work-tree") == "true"


def git_ready():
    # This folder must have its own history, not just sit in a repo that has some.
    return bool(git("log", "-1", "--format=%H", "--", "."))


def main():
    items = []  # (ok, label, fix)

    # npm on Windows installs bru.cmd; Python only finds it by that name, and must run it by its full path.
    bru = shutil.which("bru") or shutil.which("bru.cmd")
    version = ""
    if bru:
        try:
            version = subprocess.run([bru, "--version"], capture_output=True, text=True).stdout.strip()
        except OSError:
            pass
    items.append((bool(bru), f"Bruno CLI {version}".strip(), "Install it: npm install -g @usebruno/cli"))

    try:
        import yaml  # noqa: F401
        items.append((True, "PyYAML", ""))
    except ImportError:
        items.append((False, "PyYAML", "Install it: pip install pyyaml (or sudo apt install python3-yaml)"))

    # The project is usually one folder of a bigger repo: never suggest a nested git init there.
    items.append((git_ready(), "git repository with a first commit",
                  "Run: git add . && git commit -m \"api-test: setup: start from the template\" -- ." if inside_repo()
                  else "Run: git init && git add . && git commit -m \"api-test: setup: start from the template\""))

    specs = [p for p in (ROOT / "reference").rglob("*") if p.suffix.lower() in (".json", ".yaml", ".yml")
             and re.search(r"""["']?(openapi|swagger)["']?\s*:""", p.read_text(encoding="utf-8", errors="ignore")[:2000])]
    items.append((bool(specs), "OpenAPI spec in reference/" + (f" ({specs[0].name})" if specs else ""),
                  "Tell Claude where the spec comes from (URL or file path), or put it (JSON or YAML) in reference/"))

    env, example = ROOT / "collection" / ".env", ROOT / "collection" / ".env.example"
    if not env.exists():
        items.append((False, "credentials in collection/.env",
                      "Run: cp collection/.env.example collection/.env, then fill it in yourself (never paste secrets in the chat)"))
    else:
        required = [k for k in env_names(example) if not k.startswith("WEBHOOK_")] if example.exists() else []
        values = env_names(env)
        empty = [k for k in required if not values.get(k)]
        items.append((not empty, "credentials in collection/.env" + (f" (empty: {', '.join(empty)})" if empty else ""),
                      f"Fill in {', '.join(empty)} in collection/.env (or remove it from .env.example if this API doesn't use it)"))

    brief = (ROOT / "docs" / "brief.md").read_text(encoding="utf-8")
    placeholders = re.findall(r"<[a-z][^<>\n]*>", brief)
    items.append((not placeholders, "brief filled in" + (f" ({len(placeholders)} placeholders left)" if placeholders else ""),
                  "Run /kickoff: Claude interviews you and fills in docs/brief.md"))

    plan = (ROOT / "docs" / "PLAN.md").read_text(encoding="utf-8")
    items.append(("Empty until" not in plan, "plan written (docs/PLAN.md)",
                  "/clear, switch to plan mode (Shift+Tab), then send: Read @docs/brief.md and follow its Planning request."))

    items.append(((ROOT / "ledger" / "operations.csv").exists(), "Phase 0 started (spec inventory in the ledger)",
                  "/start-phase: Claude does Phase 0 (auth, inventory, a smoke case)"))

    for ok, label, _ in items:
        print(f"  {'ok  ' if ok else 'TODO'}  {label}")
    todo = [fix for ok, _, fix in items if not ok]
    print("\nNext: " + todo[0] if todo else "\nSetup complete. Daily loop: /start-phase, work, /end-phase.")
    sys.exit(1 if todo else 0)


if __name__ == "__main__":
    main()
