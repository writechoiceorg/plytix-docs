#!/usr/bin/env python3
"""Local webhook capture server that validates what it hands to Bruno.

Usually started by scripts/webhooks.sh. Standard library only.

  POST /webhook[/...]            receive an event (from the provider or the relay); stores raw body + headers
  GET  /health                   {"ok": true, "events": N}
  GET  /events                   summaries; filters: type, match=path=value (repeatable), since (ms epoch)
  GET  /events/latest            newest event matching the same filters
  GET  /events/<n>               one event in full
  GET  /events/wait              wait for the first matching event and validate it:
                                   type=<event type>          expected type (also picks the contract)
                                   match=data.charge=ch_123   correlation with the resource the flow created
                                   since=<ms epoch>           ignore events received before the trigger
                                   timeout=<seconds>          default 30
                                   settle=<seconds>           after a match, keep listening this long to
                                                              catch duplicate deliveries (default 0)
                                 200 {event, validation}; 504 with the events that did arrive, to diagnose
  DELETE /events                 forget everything captured

Events are appended to results/webhooks/events.jsonl, so a restart keeps them.
"""

import argparse
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.webhook import ROOT, get_path, load_config, validate_event  # noqa: E402

STORE = ROOT / "results" / "webhooks" / "events.jsonl"
SENSITIVE_HEADERS = {"authorization", "cookie", "x-api-key", "api-key"}

events = []
lock = threading.Condition()
RELAY = "none"  # how events reach us: smee | cloudflared | none (set by --relay)


def load_store():
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                events.append(json.loads(line))


def save(event):
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with STORE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


def summary(event, cfg):
    body = event.get("body")
    return {"n": event["n"], "received_ms": event["received_ms"], "path": event["path"],
            "type": get_path(body, cfg["event"]["type_path"]) if isinstance(body, dict) else None,
            "id": get_path(body, cfg["event"]["id_path"]) if isinstance(body, dict) else None}


def filters(query):
    matches = {}
    for item in query.get("match", []):
        if "=" in item:
            path, value = item.split("=", 1)
            matches[path] = value
    since = int(query["since"][0]) if query.get("since", [""])[0].isdigit() else None
    return query.get("type", [None])[0], matches, since


def matching(cfg, expected_type, matches, since):
    found = []
    for e in events:
        body = e.get("body")
        if since and e["received_ms"] < since:
            continue
        if expected_type and not (isinstance(body, dict) and get_path(body, cfg["event"]["type_path"]) == expected_type):
            continue
        if any(not isinstance(body, dict) or str(get_path(body, p)) != v for p, v in matches.items()):
            continue
        found.append(e)
    return found


class Handler(BaseHTTPRequestHandler):
    server_version = "webhook-capture/1"

    def log_message(self, fmt, *args):  # one short line per webhook, nothing for polling
        pass

    def send_json(self, status, data):
        raw = json.dumps(data, ensure_ascii=False, indent=2).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        url = urlparse(self.path)
        if not url.path.startswith("/webhook"):
            return self.send_json(404, {"error": "POST to /webhook"})
        length = int(self.headers.get("content-length") or 0)
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        try:
            body = json.loads(raw) if raw else None
        except ValueError:
            body = raw
        headers = {k.lower(): ("<redacted>" if k.lower() in SENSITIVE_HEADERS else v) for k, v in self.headers.items()}
        with lock:
            event = {"n": len(events) + 1, "received_ms": int(time.time() * 1000), "path": url.path,
                     "via": RELAY, "headers": headers, "raw": raw, "body": body}
            events.append(event)
            save(event)
            lock.notify_all()
        cfg = load_config()
        print(f"[webhook] #{event['n']} {summary(event, cfg)['type'] or 'unknown type'}", flush=True)
        self.send_json(200, {"received": event["n"]})

    def do_DELETE(self):
        if urlparse(self.path).path != "/events":
            return self.send_json(404, {"error": "not found"})
        with lock:
            events.clear()
            STORE.unlink(missing_ok=True)
        self.send_json(200, {"cleared": True})

    def do_GET(self):
        url = urlparse(self.path)
        query = parse_qs(url.query)
        cfg = load_config()
        expected_type, matches, since = filters(query)
        if url.path == "/health":
            return self.send_json(200, {"ok": True, "events": len(events)})
        if url.path == "/events":
            with lock:
                return self.send_json(200, [summary(e, cfg) for e in matching(cfg, expected_type, matches, since)])
        if url.path == "/events/latest":
            with lock:
                found = matching(cfg, expected_type, matches, since)
            return self.send_json(200, found[-1] if found else None)
        if url.path.startswith("/events/") and url.path.rsplit("/", 1)[1].isdigit():
            n = int(url.path.rsplit("/", 1)[1])
            with lock:
                event = next((e for e in events if e["n"] == n), None)
            return self.send_json(200 if event else 404, event or {"error": f"no event {n}"})
        if url.path == "/events/wait":
            timeout = float(query.get("timeout", ["30"])[0])
            settle = float(query.get("settle", ["0"])[0])
            deadline = time.time() + timeout
            with lock:
                while True:
                    found = matching(cfg, expected_type, matches, since)
                    if found or time.time() >= deadline:
                        break
                    lock.wait(timeout=max(0.1, deadline - time.time()))
                # Settle: keep listening briefly so duplicate deliveries are counted before validating.
                settle_end = time.time() + (settle if found else 0)
                while time.time() < settle_end:
                    lock.wait(timeout=max(0.05, settle_end - time.time()))
                snapshot = list(events)
            if not found:
                arrived = [summary(e, cfg) for e in snapshot if not since or e["received_ms"] >= since]
                hint = ("nothing arrived at all: is the webhook URL registered and the event subscribed? "
                        "Is the relay running (scripts/webhooks.sh status)?" if not arrived else
                        "events arrived but none matched: check the expected type and the match values")
                return self.send_json(504, {"event": None, "timeout_s": timeout, "expected_type": expected_type,
                                            "match": matches, "arrived": arrived[-10:], "hint": hint})
            event = found[0]
            validation = validate_event(event, expected_type, matches, snapshot, cfg, since)
            public = {k: v for k, v in event.items() if k != "raw"}
            return self.send_json(200, {"event": public, "validation": validation})
        self.send_json(404, {"error": "not found"})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=3001)
    ap.add_argument("--relay", default="none", choices=["smee", "cloudflared", "none"])
    args = ap.parse_args()
    global RELAY
    RELAY = args.relay
    load_store()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"webhook capture server on http://localhost:{args.port}, relay {RELAY} ({len(events)} stored events)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
