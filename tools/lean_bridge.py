#!/usr/bin/env python3
"""A local HTTP bridge so a browser-based model (or page) can run Lean.

Run from anywhere:

    python tools/lean_bridge.py

Then:

    GET  http://127.0.0.1:8787/            small editor page
    GET  http://127.0.0.1:8787/health      toolchain and Lean version
    GET  http://127.0.0.1:8787/declarations  names exported by Fold/
    POST http://127.0.0.1:8787/check       typecheck a snippet

`POST /check` takes JSON `{"code": "..."}` (or a text/plain body) and
returns JSON with `ok`, the parsed diagnostics and the raw output. The
snippet is compiled with `lake env lean` in the repository root, so
`import Fold` resolves to the built library. If the snippet has no
`import` line, `import Fold` is prepended.

Every response carries an `Access-Control-Allow-Origin` header only when
`--allow-origin` is set, so the built-in editor works same-origin and a page
from another origin must be named explicitly. The server binds 127.0.0.1 and
executes the snippet as Lean, so treat it as local code execution: pass
`--token` to require `X-Bridge-Token` (or `?token=`) as well.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

ROOT = Path(__file__).resolve().parent.parent
MAX_BODY = 256 * 1024
DIAGNOSTIC = re.compile(
    r"^(?P<file>.+?):(?P<line>\d+):(?P<col>\d+):\s*"
    r"(?P<severity>error|warning|info):\s*(?P<message>.*)$",
    re.MULTILINE,
)
DECLARATION = re.compile(
    r"^\s*(?:@\[[^\]]*\]\s*)?(?:private\s+|protected\s+|noncomputable\s+)*"
    r"(theorem|lemma|def|abbrev|structure|inductive|class|instance)\s+"
    r"([A-Za-z_][A-Za-z0-9_'.]*)",
    re.MULTILINE,
)

STARTED = time.time()
ARGS: argparse.Namespace


def run_lean(source: str) -> dict:
    """Typecheck one snippet in a throwaway file under the repository."""
    if not re.search(r"^\s*import\s", source, re.MULTILINE):
        source = "import Fold\n\n" + source
    work_root = ROOT / ".lake"
    work_root.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="fold-check-", dir=work_root))
    try:
        target = work / "Check.lean"
        target.write_text(source, encoding="utf-8")
        began = time.perf_counter()
        try:
            proc = subprocess.run(
                ["lake", "env", "lean", str(target)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=ARGS.timeout,
            )
            code, out, err = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            code = 124
            out = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
            err = f"timed out after {ARGS.timeout}s"
        except OSError as exc:
            code = 127
            out = ""
            err = f"could not run lake: {exc}"
        elapsed = round((time.perf_counter() - began) * 1000)
        messages: list[dict] = []
        matches = list(DIAGNOSTIC.finditer(out))
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(out)
            messages.append(
                {
                    "severity": match["severity"],
                    "line": int(match["line"]),
                    "column": int(match["col"]),
                    "message": out[match.end():end].strip(),
                }
            )
        return {
            "ok": code == 0 and not any(m["severity"] == "error" for m in messages),
            "exit": code,
            "durationMs": elapsed,
            "messages": messages,
            "stdout": out,
            "stderr": err,
        }
    finally:
        shutil.rmtree(work, ignore_errors=True)


def declarations() -> list[dict]:
    found = []
    for path in sorted((ROOT / "Fold").rglob("*.lean")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in DECLARATION.finditer(text):
            found.append(
                {
                    "kind": match[1],
                    "name": match[2],
                    "file": path.relative_to(ROOT).as_posix(),
                }
            )
    return found


def lean_version() -> str:
    try:
        proc = subprocess.run(
            ["lake", "env", "lean", "--version"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return proc.stdout.strip() or proc.stderr.strip()
    except OSError as exc:  # elan/lake missing from PATH
        return f"unavailable: {exc}"


class Handler(BaseHTTPRequestHandler):
    server_version = "FoldLeanBridge/1.0"

    def log_message(self, fmt: str, *args: object) -> None:
        message = fmt % args
        sys.stderr.write("%s %s\n" % (self.address_string(), re.sub(r"token=[^&\s]+", "token=***", message)))

    # ---------------------------------------------------------------- plumbing
    def send(self, status: int, body: bytes, ctype: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        if ARGS.allow_origin:
            self.send_header("Access-Control-Allow-Origin", ARGS.allow_origin)
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Bridge-Token")
            if ARGS.allow_origin != "*":
                self.send_header("Vary", "Origin")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def json(self, status: int, payload: object) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send(status, body, "application/json; charset=utf-8")

    def authorized(self) -> bool:
        if not ARGS.token:
            return True
        header = self.headers.get("X-Bridge-Token", "")
        query = self.path.partition("?")[2]
        token = parse_qs(query).get("token", [""])[0]
        return header == ARGS.token or token == ARGS.token

    # ------------------------------------------------------------------ routes
    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send(204, b"", "text/plain")

    def do_GET(self) -> None:  # noqa: N802
        if not self.authorized():
            self.json(401, {"error": "missing or wrong token"})
            return
        route = self.path.partition("?")[0]
        if route == "/":
            self.send(200, PAGE.encode("utf-8"), "text/html; charset=utf-8")
        elif route == "/health":
            self.json(
                200,
                {
                    "ok": True,
                    "root": str(ROOT),
                    "toolchain": (ROOT / "lean-toolchain").read_text().strip(),
                    "lean": lean_version(),
                    "uptimeSeconds": round(time.time() - STARTED),
                },
            )
        elif route == "/declarations":
            self.json(200, {"declarations": declarations()})
        else:
            self.json(404, {"error": f"no route {route}"})

    def do_POST(self) -> None:  # noqa: N802
        if not self.authorized():
            self.json(401, {"error": "missing or wrong token"})
            return
        route = self.path.partition("?")[0]
        if route != "/check":
            self.json(404, {"error": f"no route {route}"})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            self.json(400, {"error": "bad Content-Length"})
            return
        if length < 0:
            self.json(400, {"error": "bad Content-Length"})
            return
        if length > MAX_BODY:
            self.json(413, {"error": f"body over {MAX_BODY} bytes"})
            return
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw.decode("utf-8")) if raw else {}
        except (UnicodeDecodeError, json.JSONDecodeError):
            body = {"code": raw.decode("utf-8", "replace")}
        code = body.get("code", "")
        if not isinstance(code, str) or not code.strip():
            self.json(400, {"error": "expected a non-empty `code` string"})
            return
        self.json(200, run_lean(code))


PAGE = """<!doctype html>
<meta charset="utf-8">
<title>Fold / Lean bridge</title>
<style>
  :root { color-scheme: dark; }
  body { margin: 0; font: 15px/1.5 ui-monospace, Consolas, monospace;
         background: #14161a; color: #e6e6e6; }
  main { max-width: 900px; margin: 0 auto; padding: 24px; }
  h1 { font-size: 18px; font-weight: 600; letter-spacing: .02em; }
  #status { color: #8a8f98; font-size: 13px; margin-bottom: 12px; }
  textarea { width: 100%; min-height: 260px; box-sizing: border-box;
             background: #0e1013; color: #e6e6e6; border: 1px solid #2a2f37;
             border-radius: 6px; padding: 12px; font: inherit; resize: vertical; }
  button { background: #2f6feb; color: #fff; border: 0; border-radius: 6px;
           padding: 8px 14px; font: inherit; cursor: pointer; margin: 10px 8px 10px 0; }
  button.ghost { background: #232830; }
  pre { background: #0e1013; border: 1px solid #2a2f37; border-radius: 6px;
        padding: 12px; white-space: pre-wrap; overflow-wrap: anywhere; }
  .ok { color: #4ade80; } .bad { color: #f87171; }
</style>
<main>
  <h1>Fold / Lean bridge</h1>
  <div id="status">checking toolchain&hellip;</div>
  <textarea id="code" spellcheck="false">import Fold

#check Fold.double
#check Fold.double_bijective_iff_odd

example : Fold.double 7 (by decide) 3 = 6 := by decide

example (x : Fin 7) : Fold.iterate (Fold.double 7 (by decide)) 3 x = x :=
  Fold.double7_iter_three x</textarea>
  <div>
    <button onclick="check()">Check (Ctrl+Enter)</button>
    <button class="ghost" onclick="docs()">Declarations</button>
    <button class="ghost" onclick="health()">Health</button>
  </div>
  <pre id="out">Ctrl+Enter to typecheck.</pre>
</main>
<script>
const out = document.getElementById('out');
const code = document.getElementById('code');
const TOKEN = new URLSearchParams(location.search).get('token') || '';
const auth = TOKEN ? { 'X-Bridge-Token': TOKEN } : {};
const show = (v) => { out.textContent = typeof v === 'string' ? v : JSON.stringify(v, null, 2); };
async function check() {
  show('checking…');
  const r = await fetch('/check', { method: 'POST',
    headers: { 'Content-Type': 'application/json', ...auth },
    body: JSON.stringify({ code: code.value }) });
  const d = await r.json();
  out.className = d.ok ? 'ok' : 'bad';
  show((d.ok ? 'OK  ' : 'FAIL  ') + d.durationMs + ' ms\\n\\n' + d.stdout + (d.stderr ? '\\n' + d.stderr : ''));
}
async function health() {
  const d = await (await fetch('/health', { headers: auth })).json();
  show(d);
}
async function docs() {
  const d = await (await fetch('/declarations', { headers: auth })).json();
  show(d.declarations.map(x => x.kind.padEnd(10) + x.name + '  (' + x.file + ')').join('\\n'));
}
addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) check(); });
fetch('/health', { headers: auth }).then(r => r.json()).then(d => {
  document.getElementById('status').textContent =
    d.lean + '  ·  ' + d.toolchain + '  ·  ' + d.root;
});
</script>
"""


def main() -> None:
    global ARGS
    parser = argparse.ArgumentParser(description="Local HTTP bridge to Lean.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--timeout", type=int, default=60,
                        help="seconds allowed for one check (default 60)")
    parser.add_argument("--token", default="",
                        help="require X-Bridge-Token / ?token= on every request")
    parser.add_argument("--allow-origin", default="",
                        help="CORS origin to allow (e.g. https://example.com, or '*'); default: none")
    ARGS = parser.parse_args()
    server = ThreadingHTTPServer((ARGS.host, ARGS.port), Handler)
    print(f"lean bridge on http://{ARGS.host}:{ARGS.port}/  (root {ROOT})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
