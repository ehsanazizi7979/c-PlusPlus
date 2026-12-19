#!/usr/bin/env python3
"""Live demo server for chapter1.html.

Serves the self-contained chapter summary at / and exposes POST /run, which
compiles the submitted C++ with real g++ and returns actual program output.

Usage:  python3 demo_server.py [port]     (default port 8000)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(ROOT, "chapter1.html")
MAX_SOURCE = 64 * 1024      # 64 KB of C++
MAX_OUTPUT = 32 * 1024      # 32 KB of output returned
COMPILE_TIMEOUT = 20        # seconds
RUN_TIMEOUT = 5             # seconds
CXX = os.environ.get("CXX", "g++")
CXX_FLAGS = ["-std=c++20", "-O0", "-Wall", "-Wextra"]


def truncate(text, limit=MAX_OUTPUT):
    if text is None:
        return ""
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... [output truncated at {limit} bytes]"


def compile_and_run(source: str, stdin_data: str):
    result = {"compiled": False, "compile_stderr": "", "stdout": "",
              "stderr": "", "exit_code": -1}
    workdir = tempfile.mkdtemp(prefix="cppdemo_")
    try:
        src = os.path.join(workdir, "main.cpp")
        exe = os.path.join(workdir, "prog")
        with open(src, "w", encoding="utf-8") as f:
            f.write(source)

        comp = subprocess.run(
            [CXX, *CXX_FLAGS, "-o", exe, src],
            capture_output=True, text=True, timeout=COMPILE_TIMEOUT,
            start_new_session=True,
        )
        result["compile_stderr"] = truncate(comp.stderr or comp.stdout)
        if comp.returncode != 0:
            result["exit_code"] = comp.returncode
            return result
        result["compiled"] = True

        try:
            run = subprocess.run(
                [exe], input=stdin_data, capture_output=True, text=True,
                timeout=RUN_TIMEOUT, start_new_session=True, cwd=workdir,
            )
            result["stdout"] = truncate(run.stdout)
            result["stderr"] = truncate(run.stderr)
            result["exit_code"] = run.returncode
        except subprocess.TimeoutExpired:
            result["stdout"] = "[program killed after 5 second timeout]"
            result["exit_code"] = -9
        return result
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "CppDemo/1.0"

    def _send(self, code, ctype, body):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path in ("/", "/index.html", "/chapter1.html"):
            with open(PAGE, "rb") as f:
                self._send(200, "text/html; charset=utf-8", f.read())
        elif self.path == "/health":
            self._send(200, "application/json", json.dumps({"ok": True}))
        else:
            self._send(404, "text/plain; charset=utf-8", "not found")

    def do_POST(self):
        if self.path != "/run":
            self._send(404, "application/json", json.dumps({"error": "not found"}))
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > MAX_SOURCE * 2:
                raise ValueError("request too large")
            raw = self.rfile.read(length)
            payload = json.loads(raw or b"{}")
            source = payload.get("source", "")
            stdin_data = payload.get("stdin", "")
            if not isinstance(source, str) or not source.strip():
                raise ValueError("empty source")
            if len(source) > MAX_SOURCE:
                raise ValueError("source too large (64 KB max)")
            if not isinstance(stdin_data, str):
                raise ValueError("stdin must be a string")
        except Exception as exc:
            self._send(400, "application/json", json.dumps({"error": str(exc)}))
            return

        result = compile_and_run(source, stdin_data)
        self._send(200, "application/json", json.dumps(result))

    def log_message(self, fmt, *args):
        sys.stderr.write("[demo] %s\n" % (fmt % args))


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", "8000"))
    httpd = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Live demo server on http://0.0.0.0:{port}  (serving {PAGE})")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
