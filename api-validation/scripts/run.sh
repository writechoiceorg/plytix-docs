#!/usr/bin/env bash
# Run Bruno requests, save the raw report in results/, update the ledger and
# the saved examples, and print only a short summary.
#
# Usage: scripts/run.sh <target> [extra bru options]
#   <path>    a file or folder inside collection/, e.g. endpoints/PET-pet or flows/UC-001-adopt-a-pet
#   tag:PET   every endpoint case tagged PET
#   todo      only what status.py --todo lists (not tested, failed, stale)
#   finding:F-004  re-check one finding: runs its evidence request (or its whole flow)
#   all       full regression: every case and every flow
# Environment: BRU_ENV (default: sandbox). Steps tagged "manual" never run here, and flows that have one
# are left out of "all" and "todo": the steps after a browser step need it done first. Run those with
# python3 scripts/browser.py UC-NNN.
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# Windows (Git Bash): Python would print the summary in the console's legacy code page and hang or crash.
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
ENV_NAME="${BRU_ENV:-sandbox}"
target="${1:?usage: scripts/run.sh <path|tag:TAG|todo|all> [bru options]}"
shift

stamp="$(date +%Y-%m-%dT%H%M%S)"
mkdir -p "$ROOT/results"
report="$ROOT/results/$stamp.json"
log="$ROOT/results/$stamp.log"

extra=(-r --exclude-tags=manual)
case "$target" in
  all)
    paths=(endpoints)
    while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && paths+=("$line"); done < <(python3 "$ROOT/scripts/status.py" --auto-flows)
    skipped="$(cd "$ROOT/collection" && grep -rl --include='Step *.yml' -e '- manual' flows 2>/dev/null | cut -d/ -f2 | sort -u | cut -c1-6 | tr '\n' ' ')"
    [ -n "$skipped" ] && echo "not run, they have browser steps: ${skipped}(python3 scripts/browser.py <UC-NNN>)" ;;
  tag:*) paths=(endpoints); extra+=(--tags="${target#tag:}") ;;
  finding:*)
    path="$(python3 "$ROOT/scripts/status.py" --finding "${target#finding:}")" || exit 1
    path="${path%$'\r'}"  # Python on Windows ends lines with \r\n
    paths=("$path") ;;
  todo)
    paths=()
    while IFS= read -r line; do line="${line%$'\r'}"; [ -n "$line" ] && paths+=("$line"); done < <(python3 "$ROOT/scripts/status.py" --paths)
    if [ "${#paths[@]}" -eq 0 ]; then echo "nothing to run: every case and approved flow is proven"; exit 0; fi ;;
  *)
    paths=("${target#collection/}")
    # A whole flow with a browser step would fail at the step after it: that needs browser.py.
    if [ -d "$ROOT/collection/${paths[0]}" ] && grep -rlq --include='Step *.yml' -e '- manual' "$ROOT/collection/${paths[0]}" 2>/dev/null; then
      uc="$(basename "${paths[0]}" | cut -c1-6)"
      echo "${paths[0]} has a browser step: run it with python3 scripts/browser.py $uc (or run single steps by file)"
      exit 1
    fi ;;
esac

cd "$ROOT/collection" || exit 1

# Flows with webhook steps need the capture server, or every wait step just times out.
if grep -rlq --include='*.yml' -e '/events/wait' "${paths[@]}" 2>/dev/null; then
  port="$(grep -E '^WEBHOOK_PORT=' .env 2>/dev/null | cut -d= -f2 | tr -d '\r')"
  if ! curl -sf -m 3 "http://localhost:${WEBHOOK_PORT:-${port:-3001}}/health" >/dev/null; then
    echo "these requests wait for webhooks, but the capture server is not running: scripts/webhooks.sh start"
    exit 1
  fi
fi

bru run "${paths[@]}" --env "$ENV_NAME" "${extra[@]}" --reporter-json "$report" "$@" >"$log" 2>&1
rc=$?

if [ ! -s "$report" ]; then
  echo "bru run produced no report (exit $rc). Last lines of $log:"
  tail -n 15 "$log"
  exit 1
fi
RUN_TARGET="$target" python3 "$ROOT/scripts/record.py" "$report"
# Keep READMEs, reports/report.md and reports/findings.md current after every run.
python3 "$ROOT/scripts/build_docs.py" >/dev/null || echo "warning: build_docs.py failed; run it to see why"
exit $rc
