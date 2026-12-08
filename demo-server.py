#!/usr/bin/env python3
"""Tiny demo server for chapter1.html.

Serves the Chapter 1 summary page and provides a small compile-and-run API so
that the page's "Run" buttons can execute the C++ examples with g++.

    python3 demo-server.py [port]          # default port: 8000

C++20's <format> header (Chapter 10) is missing from libstdc++ before GCC 13.
Everything else is compiled with g++, but sources that include <format> are
compiled with the first candidate that can compile a small <format> program
(g++-14, g++-13, clang++, or zig's bundled clang with libc++). Set DEMO_CXX to
override that search.

Only chapter1.html and the two API endpoints are exposed; nothing else in the
repository (in particular not the PDFs) is served.

The /api/run endpoint compiles and executes the code it receives. It is meant
for the local live demo of this page only — do not expose it on a shared host.
"""
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, 'chapter1.html')
STANDARDS = ('c++17', 'c++20', 'c++23')
JSON_CT = 'application/json; charset=utf-8'

MAX_BODY = 256 * 1024
MAX_FILES = 8
MAX_FILE_BYTES = 64 * 1024
MAX_OUTPUT = 64 * 1024
COMPILE_TIMEOUT = 25.0
# A fallback compiler can be slow on its first build (zig c++ fills its cache).
SLOW_COMPILE_TIMEOUT = 120.0
RUN_TIMEOUT = 5.0
MAX_JOBS = 3

NAME_RE = re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}$')
SOURCE_EXT = ('.cpp', '.cc', '.cxx', '.c++')
# Lines that consist only of "..." (optionally followed by a comment) are
# elisions in the book's listings; they are removed before compiling.
ELISION_RE = re.compile(r'^\s*\.\.\.\s*(//.*)?$')

FORMAT_PROBE = ('#include <format>\n#include <string>\n'
                'int main() { std::string s = std::format("{}", 42); return int(s.size()) - 2; }\n')
# Sources that include <format> are compiled with the <format>-capable compiler.
FORMAT_INCLUDE_RE = re.compile(r'^\s*#\s*include\s*<format\s*>', re.MULTILINE)

jobs = threading.Semaphore(MAX_JOBS)


def _candidate_compilers():
    cands = []
    env = os.environ.get('DEMO_CXX', '').strip()
    if env:
        cands.append(shlex.split(env))
    for name in ('g++-14', 'g++-13', 'clang++'):
        path = shutil.which(name)
        if path:
            cands.append([path])
    # zig's bundled clang (libc++) has <format> on any machine:
    for python in ('/tmp/venv/bin/python', shutil.which('python3') or ''):
        if python and os.path.exists(python):
            cands.append([python, '-m', 'ziglang', 'c++'])
    return cands


def _has_format(cmd):
    workdir = tempfile.mkdtemp(prefix='ch1probe-')
    try:
        src = os.path.join(workdir, 'probe.cpp')
        with open(src, 'w', encoding='utf-8') as f:
            f.write(FORMAT_PROBE)
        cp = subprocess.run(cmd + ['-std=c++20', '-o', os.path.join(workdir, 'probe'), src],
                            cwd=workdir, capture_output=True, text=True, errors='replace',
                            timeout=SLOW_COMPILE_TIMEOUT)
        return cp.returncode == 0
    except Exception:
        return False
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def pick_format_compiler(default):
    """The compiler for sources that use <format>: default if it can, else a fallback."""
    if _has_format(default):
        return default
    for cmd in _candidate_compilers():
        if _has_format(cmd):
            return cmd
    return None


def compiler_version(cmd):
    try:
        out = subprocess.run(cmd + ['--version'], capture_output=True, text=True,
                             timeout=30).stdout
        line = out.splitlines()[0].strip() if out else 'g++'
    except Exception:
        line = 'g++'
    if 'ziglang' in cmd:
        line += ' via zig c++'
    return line


def compiler_name(cmd):
    """Short name for the status line of a run (e.g. "g++" or "clang via zig c++")."""
    if 'ziglang' in cmd:
        return 'clang via zig c++'
    return os.path.basename(cmd[0])


CXX = [shutil.which('g++') or 'g++']
COMPILER = compiler_version(CXX)
FORMAT_CXX = pick_format_compiler(CXX)
FORMAT_COMPILER = compiler_version(FORMAT_CXX) if FORMAT_CXX else None


def clip(text):
    if len(text) > MAX_OUTPUT:
        return text[:MAX_OUTPUT] + '\n... output truncated ...\n'
    return text


def strip_elisions(code):
    return ''.join(line for line in code.splitlines(keepends=True)
                   if not ELISION_RE.match(line))


def signal_name(number):
    try:
        return signal.Signals(number).name
    except ValueError:
        return 'signal %d' % number


def run_job(std, files, main):
    workdir = tempfile.mkdtemp(prefix='ch1demo-')
    try:
        for name, content in files.items():
            with open(os.path.join(workdir, name), 'w', encoding='utf-8') as f:
                f.write(content)

        binary = os.path.join(workdir, 'a.out')
        # Sources that use <format> need a newer library than g++ 12 provides.
        use_format_cxx = (FORMAT_CXX is not None and FORMAT_CXX != CXX and
                          any(FORMAT_INCLUDE_RE.search(text) for text in files.values()))
        cxx = FORMAT_CXX if use_format_cxx else CXX
        limit = SLOW_COMPILE_TIMEOUT if use_format_cxx else COMPILE_TIMEOUT
        cmd = cxx + ['-std=' + std, '-O0', '-Wall', '-Wextra', '-pthread',
                     '-o', binary, main]
        t0 = time.monotonic()
        try:
            cp = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True,
                                errors='replace', timeout=limit)
            compile_out = (cp.stdout or '') + (cp.stderr or '')
            compile_ok = cp.returncode == 0
        except subprocess.TimeoutExpired:
            compile_out = 'The compiler timed out after %d seconds.\n' % limit
            compile_ok = False
        except OSError as exc:
            compile_out = 'Could not start the compiler: %s\n' % exc
            compile_ok = False
        compile_ms = int((time.monotonic() - t0) * 1000)

        result = {
            'ok': False,
            'std': std,
            'compiler': compiler_name(FORMAT_CXX if use_format_cxx else CXX),
            'compile': {'ok': compile_ok, 'output': clip(compile_out),
                        'time_ms': compile_ms},
        }
        if not compile_ok:
            return result

        out_path = os.path.join(workdir, 'output.txt')
        t1 = time.monotonic()
        timed_out = False
        with open(out_path, 'wb') as outf:
            # Limits: no core files, 5 s CPU, 1 GB address space, 2 MB files,
            # 8 MB stack (so endless recursion fails fast). One option per
            # ulimit call, as POSIX requires.
            proc = subprocess.Popen(
                ['/bin/sh', '-c',
                 'ulimit -c 0; ulimit -t 5; ulimit -v 1048576; '
                 'ulimit -f 4096; ulimit -s 8192; exec ./a.out'],
                cwd=workdir, stdin=subprocess.DEVNULL, stdout=outf,
                stderr=subprocess.STDOUT, start_new_session=True)
            try:
                rc = proc.wait(timeout=RUN_TIMEOUT)
            except subprocess.TimeoutExpired:
                timed_out = True
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                rc = proc.wait()
        run_ms = int((time.monotonic() - t1) * 1000)

        sig = signal_name(-rc) if rc < 0 else None
        with open(out_path, 'rb') as f:
            data = f.read(MAX_OUTPUT + 1)
        output = data[:MAX_OUTPUT].decode('utf-8', 'replace')
        if len(data) > MAX_OUTPUT:
            output += '\n... output truncated ...\n'

        run_ok = (not timed_out) and sig is None and rc == 0
        result['run'] = {
            'ok': run_ok,
            'output': output,
            'exit_code': rc if rc >= 0 else None,
            'signal': sig,
            'timed_out': timed_out,
            'time_ms': run_ms,
        }
        result['ok'] = run_ok
        return result
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    server_version = 'Chapter1Demo/1.0'
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        sys.stderr.write('%s - %s\n' % (self.address_string(), fmt % args))

    def _send(self, status, body, ctype='text/plain; charset=utf-8'):
        if isinstance(body, str):
            body = body.encode('utf-8')
        try:
            self.send_response(status)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _json(self, status, obj):
        self._send(status, json.dumps(obj), JSON_CT)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ('/', '/chapter1.html', '/index.html'):
            try:
                with open(PAGE, 'rb') as f:
                    data = f.read()
            except OSError:
                return self._send(500, 'chapter1.html was not found next to demo-server.py\n')
            return self._send(200, data, 'text/html; charset=utf-8')
        if path == '/api/health':
            return self._json(200, {'ok': True, 'compiler': COMPILER,
                                    'format_compiler': FORMAT_COMPILER,
                                    'standards': list(STANDARDS)})
        if path == '/favicon.ico':
            try:
                self.send_response(204)
                self.end_headers()
            except (BrokenPipeError, ConnectionResetError):
                pass
            return None
        return self._send(404, 'Not found\n')

    def do_POST(self):
        path = urlsplit(self.path).path
        if path != '/api/run':
            return self._send(404, 'Not found\n')

        # Cross-site requests from a browser cannot reach this endpoint: a
        # JSON content type makes them CORS-preflighted, and no CORS headers
        # are sent, so the browser never sends the actual POST.
        ctype = (self.headers.get('Content-Type') or '').split(';', 1)[0].strip().lower()
        if ctype != 'application/json':
            return self._json(415, {'error': 'Expected Content-Type: application/json'})
        try:
            length = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            return self._json(413, {'error': 'Request body is empty or too large'})
        try:
            req = json.loads(self.rfile.read(length).decode('utf-8'))
        except Exception:
            return self._json(400, {'error': 'Invalid JSON body'})
        if not isinstance(req, dict):
            return self._json(400, {'error': 'Expected a JSON object'})

        std = req.get('std')
        if std not in STANDARDS:
            return self._json(400, {'error': 'std must be one of: ' + ', '.join(STANDARDS)})

        raw_files = req.get('files')
        if not isinstance(raw_files, dict) or not (1 <= len(raw_files) <= MAX_FILES):
            return self._json(400, {'error': 'files must be an object with 1 to %d entries' % MAX_FILES})

        files = {}
        total = 0
        for name, content in raw_files.items():
            if not isinstance(name, str) or not NAME_RE.match(name) or name.endswith('.'):
                return self._json(400, {'error': 'Invalid file name: %r' % (name,)})
            if not isinstance(content, str):
                return self._json(400, {'error': 'File %s must be a string' % name})
            if len(content.encode('utf-8')) > MAX_FILE_BYTES:
                return self._json(413, {'error': 'File %s is too large' % name})
            total += len(content.encode('utf-8'))
            files[name] = strip_elisions(content)
        if total > MAX_BODY:
            return self._json(413, {'error': 'The sources are too large'})

        main = req.get('main')
        if not isinstance(main, str) or main not in files:
            return self._json(400, {'error': 'main must name one of the uploaded files'})
        if not main.endswith(SOURCE_EXT):
            return self._json(400, {'error': 'main must be a C++ source file'})

        if not jobs.acquire(timeout=10):
            return self._json(503, {'error': 'The server is busy; try again in a moment'})
        try:
            result = run_job(std, files, main)
        except Exception as exc:  # keep the demo server alive
            result = None
            status = 500
            message = 'Internal error: %s' % exc
        finally:
            jobs.release()
        if result is None:
            return self._json(status, {'error': message})
        return self._json(200, result)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            sys.exit('usage: python3 demo-server.py [port]')
    if not os.path.exists(PAGE):
        sys.exit('chapter1.html was not found next to demo-server.py')
    server = Server(('0.0.0.0', port), Handler)
    print('Serving %s' % PAGE, flush=True)
    print('Compiler: %s' % COMPILER, flush=True)
    print('Open http://localhost:%d/ (bound to 0.0.0.0)' % port, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
