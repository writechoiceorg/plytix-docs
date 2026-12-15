#!/usr/bin/env bash
# Start, stop and check the local webhook capture server and its public relay.
#
# Usage: scripts/webhooks.sh <command>
#   start    start the capture server and the relay
#   stop     stop both
#   status   is everything running? which URL must the provider call?
#   url      print the public URL to register in the provider's dashboard
#   test     round trip: send a signed test event through the public URL and validate it
#
# Environment (collection/.env is loaded automatically):
#   WEBHOOK_PORT     default 3001
#   WEBHOOK_RELAY    smee        stable public URL, register it once. Re-serializes the body,
#                                so signatures can't be proven byte-exact through it (default)
#                    cloudflared byte-exact tunnel, no account. New URL every start: register
#                                it again each time. Use it to prove signatures
#                    none        the provider reaches this machine directly
#   CLOUDFLARED_BIN  path to cloudflared (default: cloudflared on PATH)
#   WEBHOOK_SECRET   signing secret from the provider, if signatures are checked
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STATE="$ROOT/results/webhooks"
SMEE_URL_FILE="$ROOT/webhooks/relay-url"
TUNNEL_URL_FILE="$STATE/tunnel-url"
mkdir -p "$STATE"
# Load collection/.env without overriding variables already set for this run.
if [ -f "$ROOT/collection/.env" ]; then
  while IFS='=' read -r key value; do
    value="${value%$'\r'}"  # .env saved with Windows line endings
    [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
    [ -z "${!key+x}" ] && export "$key=$(printf '%s' "$value" | sed -e "s/^[\"']//" -e "s/[\"']$//")"
  done < "$ROOT/collection/.env"
fi
PORT="${WEBHOOK_PORT:-3001}"
RELAY="${WEBHOOK_RELAY:-smee}"
CLOUDFLARED="${CLOUDFLARED_BIN:-cloudflared}"

alive() { [ -f "$1" ] && kill -0 "$(cat "$1")" 2>/dev/null; }
healthy() { curl -sf -m 3 "http://localhost:$PORT/health" >/dev/null 2>&1; }
# Background processes must not hold this shell's output, or callers (Claude's Bash tool) hang.
detach() {
  local log="$1"; shift
  if command -v setsid >/dev/null; then setsid nohup "$@" </dev/null >"$log" 2>&1 &
  else nohup "$@" </dev/null >"$log" 2>&1 &   # macOS has no setsid; redirects alone are enough there
  fi
  echo $!
}

public_url() {
  case "$RELAY" in
    smee)
      if [ ! -s "$SMEE_URL_FILE" ]; then
        url=$(curl -sI -m 10 https://smee.io/new | awk 'tolower($1)=="location:"{print $2}' | tr -d '\r')
        [ -n "$url" ] || { echo "could not create a smee.io channel (no internet?)" >&2; return 1; }
        echo "$url" > "$SMEE_URL_FILE"
        echo "new smee channel created: register it in the provider's dashboard" >&2
      fi
      cat "$SMEE_URL_FILE" ;;
    cloudflared)
      [ -s "$TUNNEL_URL_FILE" ] || { echo "no tunnel running: scripts/webhooks.sh start" >&2; return 1; }
      echo "$(cat "$TUNNEL_URL_FILE")/webhook" ;;
    none) echo "http://<this machine>:$PORT/webhook" ;;
  esac
}

start() {
  if healthy; then
    echo "capture server already running on :$PORT"
  else
    detach "$STATE/server.log" python3 "$ROOT/scripts/webhook_server.py" --port "$PORT" --relay "$RELAY" > "$STATE/server.pid"
    for _ in $(seq 1 15); do healthy && break; sleep 0.3; done
    healthy || { echo "capture server did not start:"; tail -5 "$STATE/server.log"; exit 1; }
    echo "capture server started on :$PORT (relay: $RELAY)"
  fi
  if alive "$STATE/relay.pid"; then echo "relay already running: $(public_url)"; return; fi
  case "$RELAY" in
    smee)
      command -v smee >/dev/null || { echo "smee missing: npm install -g smee-client"; exit 1; }
      url=$(public_url) || exit 1
      detach "$STATE/relay.log" smee --url "$url" --target "http://localhost:$PORT/webhook" > "$STATE/relay.pid"
      sleep 2
      alive "$STATE/relay.pid" || { echo "relay did not start:"; tail -5 "$STATE/relay.log"; exit 1; }
      echo "relay running: $url -> localhost:$PORT" ;;
    cloudflared)
      command -v "$CLOUDFLARED" >/dev/null || { echo "cloudflared missing: see https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/ (or CLOUDFLARED_BIN=/path)"; exit 1; }
      rm -f "$TUNNEL_URL_FILE"
      detach "$STATE/relay.log" "$CLOUDFLARED" tunnel --no-autoupdate --url "http://localhost:$PORT" > "$STATE/relay.pid"
      for _ in $(seq 1 40); do
        url=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$STATE/relay.log" | head -1)
        [ -n "$url" ] && break; sleep 0.5
      done
      [ -n "${url:-}" ] || { echo "tunnel did not start:"; tail -5 "$STATE/relay.log"; exit 1; }
      echo "$url" > "$TUNNEL_URL_FILE"
      sleep 3  # the new hostname needs a moment before it resolves
      echo "tunnel running: $url/webhook -> localhost:$PORT"
      echo "this URL is new: register it in the provider's dashboard before triggering events" ;;
    none) ;;
    *) echo "unknown WEBHOOK_RELAY=$RELAY (smee | cloudflared | none)"; exit 1 ;;
  esac
}

stop() {
  for name in relay server; do
    if alive "$STATE/$name.pid"; then kill "$(cat "$STATE/$name.pid")" && echo "$name stopped"; fi
    rm -f "$STATE/$name.pid"
  done
  rm -f "$TUNNEL_URL_FILE"
}

status() {
  if healthy; then echo "capture server: running on :$PORT, $(curl -s -m 3 "http://localhost:$PORT/health" | tr -d '\n ' )"
  else echo "capture server: stopped"; fi
  if [ "$RELAY" = "none" ]; then echo "relay: none"
  elif alive "$STATE/relay.pid"; then echo "relay: $RELAY running"
  else echo "relay: $RELAY stopped"; fi
  url=$(public_url 2>/dev/null) && echo "provider must call: $url"
  [ -n "${WEBHOOK_SECRET:-}" ] && echo "signing secret: set" || echo "signing secret: not set"
}

roundtrip() {
  healthy || { echo "capture server not running: scripts/webhooks.sh start"; exit 1; }
  target="http://localhost:$PORT/webhook"
  [ "$RELAY" != "none" ] && { target="$(public_url)" || exit 1; }
  python3 "$ROOT/scripts/webhooks.py" selftest --to "$target"
}

case "${1:-status}" in
  start) start ;;
  stop) stop ;;
  status) status ;;
  url) public_url ;;
  test) roundtrip ;;
  *) sed -n '2,21p' "$0"; exit 1 ;;
esac
