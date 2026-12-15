#!/usr/bin/env python3
"""Run a flow that has browser steps: the automated steps run by themselves, a person does the browser part.

Usage: python3 scripts/browser.py UC-NNN [--port 3002] [--return-url URL] [--wait 15] [--no-open]

It opens a page on http://localhost:<port>/ and goes through the flow's steps in order:
- automated steps run one at a time through scripts/run.sh, so results are recorded as usual;
- at a step tagged `manual`, the page shows the step's instruction (its `docs`) and an "Open" button.
  The step's own request says what the browser must do: a GET opens its URL (hosted checkout,
  OAuth consent); a POST with a form body is submitted from the browser (a 3DS challenge sent to
  the bank's page). Then the page waits for the person to come back.
- the provider sends the person back to the return URL, http://localhost:<port>/return, and the
  runner keeps everything that comes with it (query string or posted form): a parameter `status`
  becomes the variable `return_status` for the next steps, and all of them are in `return_params` (JSON).
  Steps use it as {{return_url}} in the request that creates the session; the environment's own
  value (e.g. https://example.com/hosted-return) is used when the flow runs without this script.
- if a provider refuses a localhost return URL, run with --return-url <the URL it accepts>. The page
  then asks the person to paste the URL they landed on, and the runner reads its parameters.

Every step also gets {{run_id}}, unique to the run: use it in a reference the first step sends
(merchant_reference) so a later step can look the result up by it, for providers that create the
payment under a new ID and send it back only as a POST (lost when the return URL isn't this runner).

Values a step keeps for the next ones are carried by the runner: each step runs on its own, so
`bru.setVar("name", res.body.path)` in an after-response script is read and passed on. Keep that
form (one variable, one response field); anything more complex isn't carried over.

The server listens on 127.0.0.1 only and stops when the flow ends. Secrets never reach the page:
it shows variable names, not their values, and the URL to open.
"""

import argparse
import html
import json
import re
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from lib.common import (COLLECTION, ROOT, flow_dir, is_manual, load_yaml, read_ledger, rel, request_name, today)
from record import outcome

SET_VAR = re.compile(r"""bru\.setVar\(\s*["'](\w+)["']\s*,\s*res\.(?:body|getBody\(\))((?:\.\w+|\[\d+\]|\[["'][^"']+["']\])*)\s*\)""")
PLACEHOLDER = re.compile(r"\{\{\s*([\w.]+)\s*\}\}")


def params_from(url):
    """Every key=value a provider put in a return URL: query, fragment, and pairs glued to the path.

    Some providers append "&id=..." to a return URL that has no "?" (Apexx sends
    https://example.com/hosted-return&id=...), so the path is read too.
    """
    parts = urlsplit(url)
    params = {}
    if "&" in parts.path:
        params.update(parse_qsl(parts.path.split("&", 1)[1], keep_blank_values=True))
    params.update(parse_qsl(parts.query, keep_blank_values=True))
    if "=" in parts.fragment:
        params.update(parse_qsl(parts.fragment, keep_blank_values=True))
    return params


def open_browser(url):
    """Open the runner page. WSL has no Linux browser: use the Windows one. Never fail the run over it."""
    import os
    import shutil
    wsl = "microsoft" in os.uname().release.lower() if hasattr(os, "uname") else False
    for cmd in ([["wslview", url], ["cmd.exe", "/c", "start", "", url]] if wsl else []):
        if shutil.which(cmd[0]):
            if subprocess.run(cmd, capture_output=True).returncode == 0:
                return True
    if not wsl:
        try:
            return webbrowser.open(url)
        except webbrowser.Error:
            return False
    return False


def step_number(path):
    m = re.match(r"Step (\d+)\b", path.name)
    return int(m.group(1)) if m else 0


def env_values(env_name):
    """Plain values from the environment file. {{process.env.X}} secrets are never loaded."""
    path = COLLECTION / "environments" / f"{env_name}.yml"
    values = {}
    for var in (load_yaml(path).get("variables") or []) if path.exists() else []:
        value = str(var.get("value", ""))
        if "process.env" not in value:
            values[var.get("name")] = value
    return values


def render(text, variables):
    return PLACEHOLDER.sub(lambda m: str(variables.get(m.group(1), m.group(0))), str(text or ""))


def walk(data, path):
    for key in re.findall(r"\.(\w+)|\[(\d+)\]|\[[\"']([^\"']+)[\"']\]", path):
        name, number, quoted = key
        try:
            data = data[int(number)] if number else data[name or quoted]
        except (KeyError, IndexError, TypeError, ValueError):
            return None
    return data


def kept_values(step_data, response):
    """What the step's after-response scripts keep with bru.setVar, read from the real response."""
    body = response.get("data")
    if isinstance(body, str):
        try:
            body = json.loads(body)
        except ValueError:
            pass
    out = {}
    for script in (step_data.get("runtime") or {}).get("scripts") or []:
        for name, path in SET_VAR.findall(script.get("code", "")):
            value = walk(body, path)
            if value is not None:
                out[name] = value if isinstance(value, str) else json.dumps(value)
    return out


class Runner:
    def __init__(self, args):
        self.args = args
        self.lock = threading.Lock()
        self.returned = threading.Event()
        self.state = {"phase": "starting", "flow": args.uc_id, "title": "", "step": "", "instruction": "",
                      "open": "", "paste": False, "log": [], "kept": []}
        self.manual = None  # the manual step being waited on: (data, url, method, form)
        self.params = None

    def update(self, **kw):
        with self.lock:
            self.state.update(kw)

    def log(self, line):
        print(line)
        with self.lock:
            self.state["log"].append(line)

    def capture(self, params):
        if self.manual is None or self.returned.is_set():
            return False
        self.params = params
        self.returned.set()
        return True


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Flow runner</title><style>
:root{--bg:#fafaf9;--fg:#1c1917;--muted:#57534e;--card:#fff;--line:#e7e5e4;--accent:#1d4ed8;--ok:#15803d;--bad:#b91c1c;--wait:#b45309}
@media (prefers-color-scheme:dark){:root{--bg:#1c1917;--fg:#f5f5f4;--muted:#a8a29e;--card:#292524;--line:#44403c;--accent:#60a5fa;--ok:#4ade80;--bad:#f87171;--wait:#fbbf24}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif}
main{max-width:720px;margin:0 auto;padding:24px 16px}
h1{font-size:1.3rem;margin:0 0 4px}.muted{color:var(--muted)}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin:16px 0}
.phase{font-weight:600}.running{color:var(--accent)}.waiting{color:var(--wait)}.done{color:var(--ok)}.failed{color:var(--bad)}
button.secondary{background:transparent;color:var(--accent);border:1px solid var(--accent)}
a.button,button{display:inline-block;background:var(--accent);color:#fff;border:0;border-radius:8px;padding:10px 16px;font:inherit;text-decoration:none;cursor:pointer}
input{width:100%;box-sizing:border-box;padding:8px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg);font:inherit;margin:8px 0}
pre{white-space:pre-wrap;word-break:break-word;font-size:.85rem;margin:0}
</style></head><body><main>
<h1 id="title">Flow runner</h1><div class="muted" id="sub"></div>
<div class="card"><div class="phase" id="phase"></div><div id="step"></div></div>
<div class="card" id="todo" hidden><pre id="instruction"></pre><p><a class="button" id="open" href="/go" target="_blank" rel="noopener">Open the page</a></p>
<form id="paste" method="post" action="/paste" hidden><label>When you're done, paste the address of the page you landed on:<input name="url" required></label><button>Continue</button></form>
<form id="nothing" method="post" action="/done"><p class="muted" id="nothing-hint">If the page you land on shows nothing useful in its address (no <code>?</code> or <code>&amp;</code> values), the next steps don't need it:</p><button class="secondary">I've finished in the browser, continue</button></form></div>
<div class="card"><pre id="log"></pre></div>
</main><script>
const phases={starting:"Starting",running:"Running automated steps",waiting:"Your turn: do this in the browser",done:"Flow finished",failed:"Stopped"};
async function tick(){try{const s=await (await fetch('/state')).json();
document.getElementById('title').textContent=s.flow+' '+s.title;
const p=document.getElementById('phase');p.textContent=phases[s.phase]||s.phase;p.className='phase '+s.phase;
document.getElementById('step').textContent=s.step;
document.getElementById('sub').textContent=s.kept.length?'Carried between steps: '+s.kept.join(', '):'';
document.getElementById('todo').hidden=s.phase!=='waiting';
document.getElementById('instruction').textContent=s.instruction;
document.getElementById('open').hidden=!s.open;document.getElementById('paste').hidden=!s.paste;
document.getElementById('log').textContent=s.log.join('\\n');
if(s.phase==='done'||s.phase==='failed')return;}catch(e){return}setTimeout(tick,1500)}tick();
</script></body></html>"""

BACK = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Flow runner</title></head>
<body style="font:16px system-ui;max-width:600px;margin:40px auto;padding:0 16px">
<h1 style="font-size:1.2rem">{msg}</h1><p><a href="/">Back to the runner</a></p></body></html>"""


NO_VALUES = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Flow runner</title></head>
<body style="font:16px system-ui;max-width:600px;margin:40px auto;padding:0 16px">
<h1 style="font-size:1.2rem">That address has no values in it.</h1>
<p>If you haven't paid yet, finish in the browser first, then come back.</p>
<p>If you have finished and the page you landed on has an empty address (some providers send the result another
way), continue: the next steps don't need it.</p>
<form method="post" action="/done"><button style="font:inherit;padding:10px 16px">I've finished, continue</button></form>
<p><a href="/">Back to the runner</a></p></body></html>"""


def handler(runner):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, kind="text/html; charset=utf-8", headers=None):
            raw = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(raw)

        def form(self):
            n = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(n).decode("utf-8", "replace") if n else ""
            if "json" in (self.headers.get("Content-Type") or ""):
                try:
                    data = json.loads(raw)
                    return {k: v if isinstance(v, str) else json.dumps(v) for k, v in data.items()}
                except (ValueError, AttributeError):
                    return {}
            return dict(parse_qsl(raw, keep_blank_values=True))

        def returned(self, params):
            msg = ("Received. You can close this tab and go back to the runner." if runner.capture(params)
                   else "Nothing is waiting for this. Go back to the runner.")
            self.send(200, BACK.format(msg=html.escape(msg)))

        def do_GET(self):
            path = urlsplit(self.path)
            if path.path == "/":
                self.send(200, PAGE)
            elif path.path == "/state":
                with runner.lock:
                    self.send(200, json.dumps(runner.state), "application/json")
            elif path.path == "/go" and runner.manual:
                _, url, method, form = runner.manual
                if method == "GET":
                    self.send(302, "", headers={"Location": url})
                else:
                    # The browser has to send this one itself (e.g. a 3DS challenge to the bank's page).
                    fields = "".join(f'<input type="hidden" name="{html.escape(k)}" value="{html.escape(v)}">'
                                     for k, v in form.items())
                    self.send(200, f'<!doctype html><form id="f" method="post" action="{html.escape(url)}">{fields}'
                                   '<noscript><button>Continue</button></noscript></form>'
                                   '<script>document.getElementById("f").submit()</script>')
            elif path.path.startswith("/return"):
                self.returned(params_from(self.path))
            else:
                self.send(404, BACK.format(msg="Not found"))

        def do_POST(self):
            path = urlsplit(self.path)
            if path.path.startswith("/return"):
                params = params_from(self.path)
                params.update(self.form())
                self.returned(params)
            elif path.path == "/paste":
                url = self.form().get("url", "").strip()
                params = params_from(url)
                if not params:
                    # Either pasted too early (the hosted page itself), or the provider sends nothing in the
                    # address (it POSTs the result instead). Let the person say which.
                    self.send(200, NO_VALUES)
                    return
                self.returned(params)
            elif path.path == "/done":
                self.returned({})
            else:
                self.send(404, BACK.format(msg="Not found"))
    return Handler


def run_step(file, variables, env_name):
    """Run one step through run.sh (so it's recorded), and return (ok, reason, response)."""
    cmd = ["bash", str(ROOT / "scripts" / "run.sh"), rel(file)]
    for k, v in variables.items():
        cmd += ["--env-var", f"{k}={v}"]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          env={**__import__("os").environ, "BRU_ENV": env_name})
    m = re.search(r"(results/\S+\.json)", proc.stdout)
    if not m:
        return False, (proc.stdout + proc.stderr).strip().splitlines()[-1:] or ["run.sh failed"], {}
    report = json.loads((ROOT / m.group(1)).read_text(encoding="utf-8"))
    for block in report if isinstance(report, list) else [report]:
        for result in block.get("results") or []:
            if Path(str(result.get("path") or "")).name in (file.name, file.stem):
                ok, reason = outcome(result)
                return ok, reason, result.get("response") or {}
    results = [r for b in (report if isinstance(report, list) else [report]) for r in b.get("results") or []]
    if len(results) == 1:
        ok, reason = outcome(results[0])
        return ok, reason, results[0].get("response") or {}
    return False, "the step's result is not in the run report", {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("uc_id")
    ap.add_argument("--port", type=int, default=3002)
    ap.add_argument("--return-url", help="a return URL the provider accepts, when it refuses localhost; "
                                         "the person then pastes the URL they land on")
    ap.add_argument("--wait", type=float, default=15, help="minutes to wait for each browser step (default 15)")
    ap.add_argument("--no-open", action="store_true", help="don't open the runner page in a browser")
    ap.add_argument("--env", default=None, help="Bruno environment (default: BRU_ENV or sandbox)")
    args = ap.parse_args()
    env_name = args.env or __import__("os").environ.get("BRU_ENV", "sandbox")

    folder = flow_dir(args.uc_id)
    if not folder:
        sys.exit(f"No flow folder for {args.uc_id} in collection/flows/")
    steps = sorted(folder.glob("Step *.yml"), key=step_number)
    if not any(is_manual(load_yaml(p)) for p in steps):
        sys.exit(f"{args.uc_id} has no manual step: run it with scripts/run.sh {rel(folder)}")
    flow = next((f for f in read_ledger("flows") if f["uc_id"] == args.uc_id), {})

    runner = Runner(args)
    runner.update(title=flow.get("title", ""))
    local = f"http://localhost:{args.port}"
    return_url = args.return_url or f"{local}/return"
    paste = bool(args.return_url)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), handler(runner))
    except OSError as e:
        sys.exit(f"Port {args.port} is busy ({e}). Use --port.")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Runner page: {local}/   (Ctrl+C to stop)")
    if not args.no_open and not open_browser(f"{local}/"):
        print(f"Open {local}/ in your browser.")

    # Carried between steps: the return URL, a value unique to this run, then whatever each step keeps.
    # run_id lets the first and last steps agree on a reference (merchant_reference: "uc-{{run_id}}") when the
    # provider creates the payment under a new ID and only POSTs it to the return URL.
    variables = {"return_url": return_url, "run_id": datetime.now().strftime("%Y%m%d%H%M%S")}
    shown = env_values(env_name)
    manual_done = []
    result = "failed"
    try:
        for file in steps:
            data = load_yaml(file)
            name = request_name(data) or file.stem
            if is_manual(data):
                http = data.get("http") or {}
                values = {**shown, **variables}
                url = render(http.get("url", ""), values)
                method = str(http.get("method", "GET")).upper()
                form = {}
                body = http.get("body") or {}
                if method != "GET" and body.get("type") in ("formUrlEncoded", "form-urlencoded"):
                    form = {render(f.get("name"), values): render(f.get("value"), values)
                            for f in body.get("data") or [] if f.get("enabled", True)}
                unresolved = PLACEHOLDER.findall(url) + [v for v in form.values() if PLACEHOLDER.search(v)]
                if unresolved or not url.startswith("http"):
                    runner.log(f"STOP {name}: its URL needs values no earlier step kept ({', '.join(unresolved) or url}). "
                               "Keep them with bru.setVar(\"name\", res.body.field) in the step before.")
                    runner.update(phase="failed")
                    return 1
                runner.manual = (data, url, method, form)
                runner.returned.clear()
                runner.update(phase="waiting", step=name, instruction=str(data.get("docs") or "").strip(),
                              open=url, paste=paste)
                runner.log(f"WAIT {name}: do it in the browser ({local}/)")
                if not runner.returned.wait(args.wait * 60):
                    runner.log(f"STOP {name}: nothing came back in {args.wait:g} minutes")
                    runner.update(phase="failed")
                    return 1
                params = runner.params or {}
                runner.manual = None
                for k, v in params.items():
                    variables["return_" + re.sub(r"\W", "_", k)] = v
                variables["return_params"] = json.dumps(params)
                manual_done.append(step_number(file))
                runner.log(f"DONE {name}: " + (f"came back with {', '.join(params) or 'no values'}"))
                runner.update(phase="running", kept=sorted(variables))
                continue
            runner.update(phase="running", step=name)
            ok, reason, response = run_step(file, variables, env_name)
            if not ok:
                runner.log(f"FAIL {name}: {reason}")
                runner.update(phase="failed")
                return 1
            variables.update(kept_values(data, response))
            runner.log(f"PASS {name}")
            runner.update(kept=sorted(variables))
        result = "done"
    except KeyboardInterrupt:
        runner.log("Stopped by the user.")
        runner.update(phase="failed")
        return 130
    finally:
        log = ROOT / "results" / f"{datetime.now():%Y-%m-%dT%H%M%S}-browser-{args.uc_id}.json"
        log.parent.mkdir(exist_ok=True)
        # Names only for what steps kept (they may hold tokens); the return values are what the provider
        # sent to the browser, kept as evidence of what a real return looks like.
        log.write_text(json.dumps({"flow": args.uc_id, "result": result, "kept": sorted(variables),
                                   "returned": runner.params or {}, "log": runner.state["log"]}, indent=2),
                       encoding="utf-8")
        if result == "done":
            steps_text = ", ".join(str(n) for n in manual_done)
            subprocess.run([sys.executable, str(ROOT / "scripts" / "ledger.py"), "set", args.uc_id, "status=pass",
                            f"verified_on={today()}",
                            f"note=step {steps_text} done in the browser with scripts/browser.py ({rel(log)})"],
                           cwd=ROOT, capture_output=True)
            runner.log(f"FLOW {args.uc_id}: pass, browser step {steps_text} done by hand. Return values: {rel(log)}")
            runner.update(phase="done", step="")
        time.sleep(2)  # let the page show the last state
        server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
