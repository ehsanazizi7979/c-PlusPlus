#!/usr/bin/env python3
"""Live-demo server for the Chapter 1 summary page.

Serves:
  /        -> chapter1-summary.html (the embedded summary + figures + code)
  /health  -> JSON with the sandbox compiler info
  /run     -> POST {"code": "..."}; compiles with g++ -std=c++20 and runs it,
              returns {"compile_ok", "exit_code", "stdout", "stderr", "timed_out"}

Everything runs locally inside the sandbox. No outbound network access.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(ROOT, "chapter1-summary.html")
MAX_CODE = 64 * 1024          # 64 KB of source is plenty for the demos
MAX_OUT = 32 * 1024           # clip captured output
COMPILE_TIMEOUT = 20          # seconds
RUN_TIMEOUT = 6               # seconds
WORK = tempfile.mkdtemp(prefix="ch1_demo_")

COMPILER = shutil.which("g++") or shutil.which("clang++") or "c++"


def clip(text: str) -> str:
    text = text or ""
    if len(text) > MAX_OUT:
        return text[: MAX_OUT // 2] + "\n... [output clipped] ...\n" + text[-MAX_OUT // 2 :]
    return text


def compile_and_run(code: str) -> dict:
    tag = tempfile.mktemp(dir=WORK)  # noqa: S108 - unique name inside private tmpdir
    src, binary = tag + ".cpp", tag + ".bin"
    try:
        with open(src, "w", encoding="utf-8") as fh:
            fh.write(code)
        try:
            comp = subprocess.run(
                [COMPILER, "-std=c++20", "-O1", "-pthread", "-o", binary, src],
                capture_output=True, text=True, timeout=COMPILE_TIMEOUT,
            )
        except subprocess.TimeoutExpired:
            return {"compile_ok": False, "exit_code": None, "stdout": "",
                    "stderr": "Compilation timed out after %ds." % COMPILE_TIMEOUT,
                    "timed_out": True}
        if comp.returncode != 0:
            return {"compile_ok": False, "exit_code": None, "stdout": "",
                    "stderr": clip(comp.stderr or comp.stdout), "timed_out": False}
        try:
            run = subprocess.run(
                [binary], capture_output=True, text=True, timeout=RUN_TIMEOUT,
                cwd=WORK,
            )
            return {"compile_ok": True, "exit_code": run.returncode,
                    "stdout": clip(run.stdout), "stderr": clip(run.stderr),
                    "timed_out": False}
        except subprocess.TimeoutExpired:
            return {"compile_ok": True, "exit_code": None, "stdout": "",
                    "stderr": "", "timed_out": True}
    finally:
        for p in (src, binary):
            try:
                os.remove(p)
            except OSError:
                pass


class Handler(BaseHTTPRequestHandler):
    server_version = "Ch1Demo/1.0"

    def _send(self, status: int, body: bytes, ctype: str = "application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, obj) -> None:
        self._send(status, json.dumps(obj).encode("utf-8"))

    def do_GET(self):  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html", "/chapter1-summary.html"):
            try:
                with open(PAGE, "rb") as fh:
                    self._send(200, fh.read(), "text/html; charset=utf-8")
            except OSError:
                self._send(500, b"chapter1-summary.html not found", "text/plain")
        elif path == "/health":
            try:
                ver = subprocess.run([COMPILER, "--version"], capture_output=True,
                                     text=True, timeout=5).stdout.splitlines()[0]
            except Exception:
                ver = COMPILER
            self._json(200, {"status": "ok", "compiler": ver})
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):  # noqa: N802
        if self.path.split("?", 1)[0] != "/run":
            self._send(404, b"not found", "text/plain")
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_CODE * 2:
            self._json(400, {"error": "missing or too large body"})
            return
        try:
            code = json.loads(self.rfile.read(length)).get("code", "")
        except Exception:
            self._json(400, {"error": "invalid JSON"})
            return
        if not isinstance(code, str) or not code.strip():
            self._json(400, {"error": "empty code"})
            return
        if len(code) > MAX_CODE:
            self._json(400, {"error": "code too large (max %d bytes)" % MAX_CODE})
            return
        self._json(200, compile_and_run(code))

    def log_message(self, fmt, *args):
        sys.stdout.write("[demo] %s - %s\n" % (self.address_string(), fmt % args))
        sys.stdout.flush()


def main() -> None:
    port = int(os.environ.get("PORT", "8123"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("Chapter 1 live-demo server on http://0.0.0.0:%d (page: %s)"
          % (port, PAGE), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
