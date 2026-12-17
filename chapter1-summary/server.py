#!/usr/bin/env python3
"""Live-demo server for the interactive C++17 STL Cookbook chapter summaries.
Serves index.html + assets/examples, and compiles/runs C++17 snippets via g++.
Usage: python3 server.py [--port 8000]
"""
import argparse, json, os, subprocess, tempfile, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAX_CODE = 50_000
TIMEOUT = 8

MIME = {".html":"text/html; charset=utf-8",".css":"text/css",".js":"text/javascript",
        ".png":"image/png",".jpg":"image/jpeg",".svg":"image/svg+xml",".cpp":"text/plain; charset=utf-8",
        ".md":"text/plain; charset=utf-8",".txt":"text/plain; charset=utf-8"}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))
    def _send(self, code, body: bytes, ctype="text/plain; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            p = ROOT / "index.html"
        else:
            p = (ROOT / path.lstrip("/")).resolve()
            if ROOT not in p.parents and p != ROOT:
                return self._send(403, b"forbidden")
        if not p.is_file():
            return self._send(404, b"not found")
        ctype = MIME.get(p.suffix.lower(), "application/octet-stream")
        self._send(200, p.read_bytes(), ctype)
    def do_POST(self):
        if self.path.split("?")[0] != "/api/run":
            return self._send(404, b'{"error":"not found"}', "application/json")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > MAX_CODE + 1024:
                return self._send(413, b'{"error":"code too large"}', "application/json")
            data = json.loads(self.rfile.read(length) or b"{}")
            code = data.get("code", "")
            if not isinstance(code, str) or len(code) > MAX_CODE:
                return self._send(400, b'{"error":"invalid code"}', "application/json")
            with tempfile.TemporaryDirectory(prefix="cpp17_") as td:
                src = Path(td) / "main.cpp"
                exe = Path(td) / "prog"
                src.write_text(code, encoding="utf-8")
                try:
                    c = subprocess.run(["g++","-std=c++17","-Wall","-Wextra","-O0","-pthread","-o",str(exe),str(src)],
                                       capture_output=True, text=True, timeout=TIMEOUT)
                except subprocess.TimeoutExpired:
                    return self._send(200, json.dumps({"stdout":"","stderr":"compile timeout","exit_code":-1}).encode(), "application/json")
                if c.returncode != 0:
                    return self._send(200, json.dumps({"stdout":"","stderr":c.stderr[:8000],"exit_code":c.returncode}).encode(), "application/json")
                try:
                    r = subprocess.run([str(exe)], capture_output=True, text=True, timeout=TIMEOUT)
                    return self._send(200, json.dumps({"stdout":r.stdout[:16000],"stderr":r.stderr[:8000],"exit_code":r.returncode}).encode(), "application/json")
                except subprocess.TimeoutExpired:
                    return self._send(200, json.dumps({"stdout":"","stderr":"run timeout","exit_code":-1}).encode(), "application/json")
        except Exception as e:
            return self._send(500, json.dumps({"error":str(e)}).encode(), "application/json")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="0.0.0.0")
    a = ap.parse_args()
    print(f"Serving {ROOT} on http://{a.host}:{a.port}  (g++ C++17 live demo at POST /api/run)")
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()
