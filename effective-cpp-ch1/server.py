#!/usr/bin/env python3
"""Live-demo server for the Effective C++ Chapter 1 study guide.

Serves the static site (index.html and friends) and exposes POST /api/run,
which compiles a submitted C++ source with g++ in a scratch directory and
executes it with strict limits. Development/study tool only.
"""
import json
import os
import shutil
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8000"))
MAX_SOURCE = 64 * 1024          # bytes
MAX_OUTPUT = 64 * 1024          # bytes returned to the client
COMPILE_TIMEOUT = 30            # seconds
RUN_TIMEOUT = 10                # seconds
CXX = ["g++", "-std=c++17", "-Wall", "-O1"]

MIME = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".svg": "image/svg+xml",
    ".cpp": "text/plain; charset=utf-8",
    ".ico": "image/x-icon",
}


def compile_and_run(source: str) -> dict:
    workdir = tempfile.mkdtemp(prefix="effcpp-run-")
    try:
        src = os.path.join(workdir, "prog.cpp")
        binary = os.path.join(workdir, "prog")
        with open(src, "w") as fh:
            fh.write(source)
        comp = subprocess.run(CXX + [src, "-o", binary],
                              capture_output=True, text=True,
                              timeout=COMPILE_TIMEOUT, cwd=workdir)
        if comp.returncode != 0:
            return {"compile_error": comp.stderr[:MAX_OUTPUT]}
        run = subprocess.run([binary], capture_output=True, text=True,
                             timeout=RUN_TIMEOUT, cwd=workdir)
        return {
            "stdout": run.stdout[:MAX_OUTPUT],
            # keep compiler diagnostics visible: warnings are part of the lesson
            "stderr": (comp.stderr + run.stderr)[:MAX_OUTPUT],
            "rc": run.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"compile_error": "", "stdout": "", "stderr": "timed out", "rc": -1}
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "EffCppCh1Demo/1.0"
    protocol_version = "HTTP/1.1"

    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):  # CORS preflight
        self._send(204, b"", "text/plain")

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", ""):
            path = "/index.html"
        rel = path.lstrip("/")
        full = os.path.normpath(os.path.join(ROOT, rel))
        if not full.startswith(ROOT + os.sep) or not os.path.isfile(full):
            self._send(404, b"not found", "text/plain; charset=utf-8")
            return
        ext = os.path.splitext(full)[1].lower()
        with open(full, "rb") as fh:
            self._send(200, fh.read(), MIME.get(ext, "application/octet-stream"))

    def do_POST(self):
        if urlparse(self.path).path != "/api/run":
            self._send(404, b"not found", "text/plain; charset=utf-8")
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_SOURCE + 4096:
            self._send(413, b"payload too large", "text/plain; charset=utf-8")
            return
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            source = payload["source"]
            if not isinstance(source, str) or len(source.encode()) > MAX_SOURCE:
                raise ValueError("bad source")
        except Exception:
            self._send(400, b"expected JSON {\"source\": \"...\"}", "text/plain; charset=utf-8")
            return
        result = compile_and_run(source)
        self._send(200, json.dumps(result).encode("utf-8"), "application/json; charset=utf-8")

    def log_message(self, fmt, *args):
        print("[demo] " + fmt % args, flush=True)


def main():
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    httpd.daemon_threads = True
    print(f"Effective C++ Ch1 demo server on http://{HOST}:{PORT}/", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
