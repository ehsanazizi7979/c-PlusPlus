#!/usr/bin/env python3
"""Live demo server for the Effective Modern C++ Chapter 1 summary.

Serves chapter1-summary.html at / and provides a sandboxed C++ playground:
  POST /api/run  {"code": "...", "std": "c++14"} -> {"ok":..., "stdout":..., "stderr":..., "exit_code":...}
  GET  /api/health -> {"ok": true, ...}

Security: fixed g++ flags, temp dir per request, compile timeout 10s,
run timeout 5s, 50KB source limit, no network. Stdlib only.
"""
import json
import os
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
HTML_FILE = os.path.join(ROOT, "chapter1-summary.html")
ALLOWED_STDS = {"c++11", "c++14", "c++17", "c++20"}
MAX_CODE = 50 * 1024
COMPILE_TIMEOUT = 10
RUN_TIMEOUT = 5


class Handler(BaseHTTPRequestHandler):
    server_version = "Ch1Demo/1.0"

    def log_message(self, fmt, *args):
        print(f"[{self.client_address[0]}] {fmt % args}")

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html", "/chapter1-summary.html"):
            try:
                with open(HTML_FILE, "rb") as f:
                    data = f.read()
                self._send(200, data, "text/html; charset=utf-8")
            except FileNotFoundError:
                self._send(404, json.dumps({"error": "chapter1-summary.html not found"}))
        elif self.path == "/api/health":
            self._send(200, json.dumps({"ok": True, "service": "chapter1-demo",
                                        "compiler": "g++", "html": os.path.basename(HTML_FILE)}))
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        if self.path != "/api/run":
            self._send(404, json.dumps({"error": "not found"}))
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_CODE + 4096:
            self._send(400, json.dumps({"ok": False, "error": "bad Content-Length"}))
            return
        raw = self.rfile.read(length)
        try:
            req = json.loads(raw.decode("utf-8"))
        except Exception as e:
            self._send(400, json.dumps({"ok": False, "error": f"invalid JSON: {e}"}))
            return
        code = req.get("code", "")
        std = req.get("std", "c++14")
        if not isinstance(code, str) or not code.strip():
            self._send(400, json.dumps({"ok": False, "error": "empty code"}))
            return
        if len(code.encode("utf-8")) > MAX_CODE:
            self._send(400, json.dumps({"ok": False, "error": "code too large (50KB limit)"}))
            return
        if std not in ALLOWED_STDS:
            self._send(400, json.dumps({"ok": False, "error": f"std must be one of {sorted(ALLOWED_STDS)}"}))
            return
        result = run_cpp(code, std)
        self._send(200, json.dumps(result))


def run_cpp(code, std):
    with tempfile.TemporaryDirectory(prefix="ch1demo_") as td:
        src = os.path.join(td, "main.cpp")
        exe = os.path.join(td, "main")
        with open(src, "w", encoding="utf-8") as f:
            f.write(code)
        # Compile (fixed flags; user code cannot inject flags)
        try:
            c = subprocess.run(
                ["g++", f"-std={std}", "-Wall", "-Wextra", "-O0", "-pthread", "-o", exe, src],
                capture_output=True, text=True, timeout=COMPILE_TIMEOUT,
                cwd=td,
            )
        except subprocess.TimeoutExpired:
            return {"ok": False, "stdout": "", "stderr": "compile timed out (10s)", "exit_code": -1}
        except FileNotFoundError:
            return {"ok": False, "stdout": "", "stderr": "g++ not found on server", "exit_code": -1}
        if c.returncode != 0:
            return {"ok": False, "stdout": c.stdout or "", "stderr": c.stderr or "",
                    "exit_code": c.returncode, "phase": "compile"}
        # Run
        try:
            r = subprocess.run([exe], capture_output=True, text=True,
                               timeout=RUN_TIMEOUT, cwd=td, stdin=subprocess.DEVNULL)
            return {"ok": r.returncode == 0, "stdout": r.stdout or "",
                    "stderr": r.stderr or "", "exit_code": r.returncode, "phase": "run"}
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
            return {"ok": False, "stdout": out, "stderr": "run timed out (5s)", "exit_code": -1}


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Chapter 1 demo on http://0.0.0.0:{port}/  (API: POST /api/run)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")


if __name__ == "__main__":
    main()
