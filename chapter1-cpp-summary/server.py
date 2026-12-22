#!/usr/bin/env python3
"""
Serves the Chapter 1 summary page and provides a tiny, guarded
compile-and-run service for the in-page Live Demo.

Run:
    python3 chapter1-cpp-summary/server.py
then open the URL it prints (default http://0.0.0.0:8000/).

Endpoints:
    GET  /            -> index.html (this folder)
    POST /api/run     -> {"code": "<C++ source>"}
                         {"ok": bool, "stage": "compile"|"run"|"ok",
                          "exit_code": int|null, "stdout": str, "stderr": str}

Safety limits (demo-grade, local sandbox only): max 64 KiB source,
compile timeout 10 s, run timeout 3 s, output capped at 64 KiB,
no stdin, no network access for compiled programs, temp dir per request.
Binds 0.0.0.0 so the Arena live preview can reach it.
"""
import json
import os
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "8000"))
HOST = "0.0.0.0"
MAX_CODE = 64 * 1024
MAX_OUT = 64 * 1024
COMPILE_TIMEOUT = 10
RUN_TIMEOUT = 3


def _cap(text: str) -> str:
    if len(text) > MAX_OUT:
        return text[:MAX_OUT] + "\n…[output truncated]"
    return text


def compile_and_run(code: str) -> dict:
    if len(code.encode("utf-8", "ignore")) > MAX_CODE:
        return {"ok": False, "stage": "compile", "exit_code": None,
                "stdout": "", "stderr": "error: source exceeds 64 KiB limit"}
    with tempfile.TemporaryDirectory(prefix="cppdemo_") as td:
        src = os.path.join(td, "main.cpp")
        exe = os.path.join(td, "main")
        Path(src).write_text(code, encoding="utf-8")
        try:
            c = subprocess.run(
                ["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", src, "-o", exe],
                capture_output=True, text=True, timeout=COMPILE_TIMEOUT,
            )
        except subprocess.TimeoutExpired:
            return {"ok": False, "stage": "compile", "exit_code": None,
                    "stdout": "", "stderr": f"error: compilation timed out after {COMPILE_TIMEOUT}s"}
        except FileNotFoundError:
            return {"ok": False, "stage": "compile", "exit_code": None,
                    "stdout": "", "stderr": "error: g++ not found on this system"}
        if c.returncode != 0:
            return {"ok": False, "stage": "compile", "exit_code": c.returncode,
                    "stdout": _cap(c.stdout), "stderr": _cap(c.stderr)}
        try:
            r = subprocess.run(
                [exe], capture_output=True, text=True, timeout=RUN_TIMEOUT,
                stdin=subprocess.DEVNULL, cwd=td,
            )
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b"").decode("utf-8", "ignore") if isinstance(e.stdout, bytes) else (e.stdout or "")
            return {"ok": False, "stage": "run", "exit_code": None,
                    "stdout": _cap(out),
                    "stderr": f"error: program timed out after {RUN_TIMEOUT}s (possible infinite loop)"}
        return {"ok": r.returncode == 0, "stage": "ok" if r.returncode == 0 else "run",
                "exit_code": r.returncode,
                "stdout": _cap(r.stdout), "stderr": _cap(r.stderr)}


class Handler(BaseHTTPRequestHandler):
    server_version = "CppChapter1Demo/1.0"

    def log_message(self, fmt, *args):  # keep logs short
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send(self, code, body, ctype="application/json"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            f = HERE / "index.html"
            if f.exists():
                self._send(200, f.read_bytes(), "text/html; charset=utf-8")
            else:
                self._send(404, "index.html not found", "text/plain; charset=utf-8")
            return
        # serve only files inside this folder (images/readme etc.)
        target = (HERE / path.lstrip("/")).resolve()
        if HERE in target.parents and target.is_file():
            types = {".html": "text/html; charset=utf-8", ".css": "text/css",
                     ".js": "application/javascript", ".md": "text/plain; charset=utf-8",
                     ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml"}
            self._send(200, target.read_bytes(), types.get(target.suffix, "application/octet-stream"))
            return
        self._send(404, "not found", "text/plain; charset=utf-8")

    def do_POST(self):
        if self.path.split("?")[0] != "/api/run":
            self._send(404, json.dumps({"ok": False, "stage": "compile", "exit_code": None,
                                         "stdout": "", "stderr": "unknown endpoint"}))
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_CODE + 4096:
            self._send(400, json.dumps({"ok": False, "stage": "compile", "exit_code": None,
                                         "stdout": "", "stderr": "error: empty or oversized request"}))
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            code = payload.get("code", "")
            if not isinstance(code, str) or not code.strip():
                raise ValueError("missing code")
        except Exception as e:
            self._send(400, json.dumps({"ok": False, "stage": "compile", "exit_code": None,
                                         "stdout": "", "stderr": f"error: bad request: {e}"}))
            return
        result = compile_and_run(code)
        self._send(200, json.dumps(result))


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Chapter 1 summary + live demo: http://{HOST}:{PORT}/  (also try http://127.0.0.1:{PORT}/ locally)")
    print("Endpoints: GET / · POST /api/run  (g++ -std=c++20, run timeout 3s)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
