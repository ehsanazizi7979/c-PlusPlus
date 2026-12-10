#!/usr/bin/env python3
"""Tiny demo server for chapter1.html.

Serves the Chapter 1 summary page and provides a small compile-and-run API so
that the page's "Run" buttons can execute the C++ examples with g++.

    python3 demo-server.py [port]          # default port: 8000

C++20's <format> header (Chapter 10) and the C++20 <chrono> calendar types
with their output operators and formatters (Chapter 11) are missing from
libstdc++ before GCC 13. Everything else is compiled with g++, but sources
that include <format> or <chrono> are compiled with the first candidate that
can compile a small <format> program (g++-14, g++-13, clang++, or zig's
bundled clang with libc++). Set DEMO_CXX to override that search.
A source that includes <chrono> without <format> and without the timezone
database is first tried with g++ (it is faster and has the complete library,
which the threading demos of Chapter 12 use); only if that fails, the
fallback compiler is used.

Sources that use the chrono timezone database (current_zone(), locate_zone(),
zoned_time, utc_clock, ...) are compiled as C++23 with zig's libc++, with
-D_LIBCPP_ENABLE_EXPERIMENTAL and the four tzdb source files that ship next
to that libc++ (compiled once and cached as object files).

Only chapter1.html and the two API endpoints are exposed; nothing else in the
repository (in particular not the PDFs) is served.

The /api/run endpoint compiles and executes the code it receives. It is meant
for the local live demo of this page only — do not expose it on a shared host.
"""
import hashlib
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
# Timezone demos link the tzdb objects, which are built once (see tzdb_objects).
TZ_COMPILE_TIMEOUT = 180.0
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
# Sources that include <chrono> are compiled with the same fallback compiler:
# g++ 12 declares the C++20 calendar types but has no output operators,
# no formatters and no from_stream() for them.
CHRONO_INCLUDE_RE = re.compile(r'^\s*#\s*include\s*<chrono\s*>', re.MULTILINE)
# Names of the chrono timezone support. They are only declared when the
# timezone database is enabled, and they need its implementation at link time.
TZDB_RE = re.compile(r'\b(current_zone|locate_zone|get_tzdb|get_tzdb_list|reload_tzdb|'
                     r'remote_version|zoned_time|time_zone|sys_info|local_info|leap_second|'
                     r'utc_clock|tai_clock|gps_clock|clock_cast|choose|'
                     r'utc_time|tai_time|gps_time|utc_seconds|tai_seconds|gps_seconds)\b')
# libc++ ships the timezone database in these files (src/experimental).
TZDB_SOURCES = ('tzdb.cpp', 'time_zone.cpp', 'tzdb_list.cpp', 'chrono_exception.cpp')
# They use std::expected, so the timezone demos are compiled as C++23.
TZ_STD = 'c++23'
# Module demos name their module units in the request ("modules", in build order).
# g++ builds them with -fmodules-ts and looks the precompiled module files up by
# module name in the gcm.cache directory of the working directory.
MODULE_FLAGS = ('-fmodules-ts',)
MODULE_PROBE_IFACE = 'export module Probe;\nexport int probe(int i) { return i; }\n'
MODULE_PROBE_MAIN = 'import Probe;\nint main() { return probe(0); }\n'

jobs = threading.Semaphore(MAX_JOBS)
tzdb_lock = threading.Lock()
tzdb_cache = {}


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


def _libcxx_experimental_dir(cmd):
    """The directory with libc++'s experimental sources next to a zig command."""
    if 'ziglang' not in cmd:
        return None
    try:
        out = subprocess.run([cmd[0], '-c',
                              'import os, ziglang; print(os.path.dirname(ziglang.__file__))'],
                             capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception:
        return None
    if not out:
        return None
    srcdir = os.path.join(out, 'lib', 'libcxx', 'src', 'experimental')
    if all(os.path.isfile(os.path.join(srcdir, name)) for name in TZDB_SOURCES):
        return srcdir
    return None


def pick_tzdb_compiler():
    """The compiler that has libc++'s timezone database sources, if any."""
    for cmd in _candidate_compilers():
        srcdir = _libcxx_experimental_dir(cmd)
        if srcdir:
            return cmd, srcdir
    return None, None


def _has_modules(cmd):
    workdir = tempfile.mkdtemp(prefix='ch1probe-mod-')
    try:
        iface = os.path.join(workdir, 'probe.cppm')
        main = os.path.join(workdir, 'main.cpp')
        with open(iface, 'w', encoding='utf-8') as f:
            f.write(MODULE_PROBE_IFACE)
        with open(main, 'w', encoding='utf-8') as f:
            f.write(MODULE_PROBE_MAIN)
        obj = os.path.join(workdir, 'probe.o')
        cp = subprocess.run(cmd + ['-std=c++20'] + list(MODULE_FLAGS) +
                            ['-c', '-x', 'c++', iface, '-o', obj],
                            cwd=workdir, capture_output=True, text=True, errors='replace',
                            timeout=SLOW_COMPILE_TIMEOUT)
        if cp.returncode != 0:
            return False
        cp = subprocess.run(cmd + ['-std=c++20'] + list(MODULE_FLAGS) +
                            ['-o', os.path.join(workdir, 'probe'), main, obj],
                            cwd=workdir, capture_output=True, text=True, errors='replace',
                            timeout=SLOW_COMPILE_TIMEOUT)
        return cp.returncode == 0
    except Exception:
        return False
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def pick_modules_compiler(default):
    """The compiler for module demos: a g++ that builds module units with -fmodules-ts."""
    if _has_modules(default):
        return default
    for name in ('g++-14', 'g++-13', 'g++-12'):
        path = shutil.which(name)
        if path and _has_modules([path]):
            return [path]
    return None


def tzdb_objects(cmd, srcdir):
    """Compile libc++'s tzdb sources once; return the object files or an error text."""
    stamp = []
    for name in TZDB_SOURCES:
        st = os.stat(os.path.join(srcdir, name))
        stamp.append('%s:%d:%d' % (name, st.st_size, int(st.st_mtime)))
    key = hashlib.sha256('\0'.join([compiler_version(cmd)] + stamp).encode()).hexdigest()[:16]
    with tzdb_lock:
        if key in tzdb_cache:
            return tzdb_cache[key]
        cache = os.path.join(tempfile.gettempdir(), 'ch1demo-tzdb-' + key)
        objs = [os.path.join(cache, name[:-4] + '.o') for name in TZDB_SOURCES]
        result = objs
        if not all(os.path.isfile(obj) for obj in objs):
            tmp = tempfile.mkdtemp(prefix='ch1demo-tzdb-')
            try:
                for name, obj in zip(TZDB_SOURCES, objs):
                    cp = subprocess.run(
                        cmd + ['-std=' + TZ_STD, '-O0', '-w', '-D_LIBCPP_ENABLE_EXPERIMENTAL',
                               '-c', os.path.join(srcdir, name), '-o', os.path.join(tmp, os.path.basename(obj))],
                        cwd=tmp, capture_output=True, text=True, errors='replace',
                        timeout=TZ_COMPILE_TIMEOUT)
                    if cp.returncode != 0:
                        raise RuntimeError(((cp.stdout or '') + (cp.stderr or '')).strip())
                try:
                    os.rename(tmp, cache)
                except OSError:
                    shutil.rmtree(cache, ignore_errors=True)
                    os.rename(tmp, cache)
                tmp = None
            except Exception as exc:
                result = ('The timezone database sources of libc++ could not be compiled:\n%s\n' % exc)
            finally:
                if tmp:
                    shutil.rmtree(tmp, ignore_errors=True)
        tzdb_cache[key] = result
        return result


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
TZDB_CXX, TZDB_DIR = pick_tzdb_compiler()
TZDB_COMPILER = compiler_version(TZDB_CXX) if TZDB_CXX else None
MODULES_CXX = pick_modules_compiler(CXX)
MODULES_COMPILER = compiler_version(MODULES_CXX) if MODULES_CXX else None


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


def _compile(cmd, cwd, time_limit):
    started = time.monotonic()
    try:
        cp = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                            errors='replace', timeout=time_limit)
        output = (cp.stdout or '') + (cp.stderr or '')
        ok = cp.returncode == 0
    except subprocess.TimeoutExpired:
        output = 'The compiler timed out after %d seconds.\n' % time_limit
        ok = False
    except OSError as exc:
        output = 'Could not start the compiler: %s\n' % exc
        ok = False
    return ok, output, int((time.monotonic() - started) * 1000)


def build_modules(std, files, main, modules, workdir, binary):
    """Compile the module units in the given order, then main with their object files.

    Returns (ok, output, milliseconds, compiler label)."""
    label = compiler_name(MODULES_CXX) + ' ' + ' '.join(MODULE_FLAGS)
    if MODULES_CXX is None:
        return False, ('This program uses C++20 modules, but the compiler of this server cannot '
                       'build module units (no g++ with -fmodules-ts was found).\n'), 0, label
    base = ['-std=' + std, '-O0', '-Wall', '-Wextra', '-pthread'] + list(MODULE_FLAGS)
    out = []
    total = 0
    objs = []
    for i, name in enumerate(list(modules) + [None]):
        if name is None:
            cmd = MODULES_CXX + base + ['-o', os.path.basename(binary), main] + objs
        else:
            obj = 'm%02d.o' % i
            cmd = MODULES_CXX + base + ['-c', '-x', 'c++', name, '-o', obj]
        ok, text, ms = _compile(cmd, workdir, COMPILE_TIMEOUT)
        total += ms
        if not ok:
            out.append('$ ' + ' '.join(shlex.quote(arg) for arg in cmd) + '\n' + text)
            return False, ''.join(out), total, label
        if text.strip():
            out.append(text)
        if name is not None:
            objs.append(obj)
    return True, ''.join(out), total, label


def run_binary(workdir, binary):
    """Run the compiled program with resource limits; return its run result."""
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
    return {
        'ok': run_ok,
        'output': output,
        'exit_code': rc if rc >= 0 else None,
        'signal': sig,
        'timed_out': timed_out,
        'time_ms': run_ms,
    }


def run_job(std, files, main, modules=None):
    workdir = tempfile.mkdtemp(prefix='ch1demo-')
    try:
        for name, content in files.items():
            with open(os.path.join(workdir, name), 'w', encoding='utf-8') as f:
                f.write(content)

        binary = os.path.join(workdir, 'a.out')
        if modules:
            compile_ok, compile_out, compile_ms, label = build_modules(
                std, files, main, modules, workdir, binary)
            result = {
                'ok': False,
                'std': std,
                'compiler': label,
                'compile': {'ok': compile_ok, 'output': clip(compile_out),
                            'time_ms': compile_ms},
            }
            if not compile_ok:
                return result
            result['run'] = run_binary(workdir, binary)
            result['ok'] = result['run']['ok']
            return result

        texts = list(files.values())
        # Sources that use <format> or <chrono> need a newer library than g++ 12 provides.
        use_format_cxx = (FORMAT_CXX is not None and FORMAT_CXX != CXX and
                          any(FORMAT_INCLUDE_RE.search(text) for text in texts))
        use_chrono_cxx = (FORMAT_CXX is not None and FORMAT_CXX != CXX and
                          any(CHRONO_INCLUDE_RE.search(text) for text in texts))
        use_tzdb = use_chrono_cxx and any(TZDB_RE.search(text) for text in texts)
        cxx = FORMAT_CXX if (use_format_cxx or use_chrono_cxx) else CXX
        limit = SLOW_COMPILE_TIMEOUT if (use_format_cxx or use_chrono_cxx) else COMPILE_TIMEOUT
        used_std = std
        extra = []
        label = compiler_name(cxx)
        if use_tzdb:
            label += ' + tzdb'
            used_std = TZ_STD
            limit = TZ_COMPILE_TIMEOUT
            if TZDB_CXX is None:
                return {
                    'ok': False, 'std': used_std, 'compiler': label,
                    'compile': {'ok': False, 'time_ms': 0, 'output': clip(
                        'This program uses the chrono timezone database (current_zone(), '
                        'locate_zone(), zoned_time, utc_clock, ...).\n'
                        'The compiler of this server has no timezone database: the tzdb sources '
                        'of libc++ were not found next to it.\n')},
                }
            cxx = TZDB_CXX
            objs = tzdb_objects(TZDB_CXX, TZDB_DIR)
            if isinstance(objs, str):
                return {
                    'ok': False, 'std': used_std, 'compiler': label,
                    'compile': {'ok': False, 'time_ms': 0, 'output': clip(objs)},
                }
            extra = ['-D_LIBCPP_ENABLE_EXPERIMENTAL'] + objs

        def compile_with(cxx_cmd, extra_args, time_limit):
            cmd = cxx_cmd + ['-std=' + used_std, '-O0', '-Wall', '-Wextra', '-pthread'] + \
                  extra_args + ['-o', binary, main]
            return _compile(cmd, workdir, time_limit)

        if use_chrono_cxx and not use_format_cxx and not use_tzdb:
            # A source that only includes <chrono> for durations (e.g. the
            # threading demos of Chapter 12) does not need the fallback
            # compiler: the default compiler is faster and has the complete
            # library. Only if it fails, the fallback compiler is used (it has
            # the C++20 calendar output operators).
            compile_ok, compile_out, compile_ms = compile_with(CXX, [], COMPILE_TIMEOUT)
            label = compiler_name(CXX)
            if not compile_ok:
                compile_ok, compile_out, fallback_ms = compile_with(FORMAT_CXX, [], limit)
                compile_ms += fallback_ms
                label = compiler_name(FORMAT_CXX)
        else:
            compile_ok, compile_out, compile_ms = compile_with(cxx, extra, limit)

        result = {
            'ok': False,
            'std': used_std,
            'compiler': label,
            'compile': {'ok': compile_ok, 'output': clip(compile_out),
                        'time_ms': compile_ms},
        }
        if not compile_ok:
            return result

        result['run'] = run_binary(workdir, binary)
        result['ok'] = result['run']['ok']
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
                                    'chrono_tzdb': TZDB_COMPILER,
                                    'modules_compiler': MODULES_COMPILER,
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

        # Optional: the module units of a module demo, in the order in which they
        # have to be compiled (each one before the units that import it).
        raw_modules = req.get('modules')
        modules = None
        if raw_modules is not None:
            if (not isinstance(raw_modules, list) or not (1 <= len(raw_modules) <= MAX_FILES)
                    or any(not isinstance(name, str) or name not in files for name in raw_modules)
                    or len(set(raw_modules)) != len(raw_modules)):
                return self._json(400, {'error': 'modules must be a list of distinct file names '
                                                'of this request'})
            if main in raw_modules:
                return self._json(400, {'error': 'main must not be a module unit'})
            modules = list(raw_modules)

        if not jobs.acquire(timeout=10):
            return self._json(503, {'error': 'The server is busy; try again in a moment'})
        try:
            result = run_job(std, files, main, modules)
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
