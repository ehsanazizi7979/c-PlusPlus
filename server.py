#!/usr/bin/env python3
"""Live demo server for the Chapter 1 & 2 HTML summary.

Serves index.html and compiles/runs the demo sources with g++:
  * Chapter 1: demo.cpp in four configurations (C++03 / C++11+, NRVO on/off)
  * Chapter 2: demo_ch2.cpp plus three intentionally ill-formed binding cases
"""

import html
import json
import os
import subprocess
import tempfile
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(ROOT, "index.html")

CH1_SRC = os.path.join(ROOT, "demo.cpp")
CH1_VARIANTS = [
    ("cpp03", "C++03 — before move semantics (NRVO available)",
     ["g++", "-std=c++03", "-O0"]),
    ("cpp11", "C++11+ — with move semantics (NRVO available)",
     ["g++", "-std=c++17", "-O0"]),
    ("cpp03_no_nrvo", "C++03 — no NRVO (-fno-elide-constructors)",
     ["g++", "-std=c++03", "-O0", "-DNO_ELIDE", "-fno-elide-constructors"]),
    ("cpp11_no_nrvo", "C++11+ — no NRVO (-fno-elide-constructors)",
     ["g++", "-std=c++17", "-O0", "-DNO_ELIDE", "-fno-elide-constructors"]),
]

CH2_SRC = os.path.join(ROOT, "demo_ch2.cpp")
CH2_ERR_SRC = os.path.join(ROOT, "demo_ch2_errors.cpp")
CH2_ERROR_CASES = [
    ("CASE_REF", "std::string&& r1{s}; — bind rvalue ref to named lvalue"),
    ("CASE_FOO", "foo(s); — pass named lvalue to std::string&& parameter"),
    ("CASE_NONCONST_LREF", "foo3(std::move(s)); — pass std::move() to std::string&"),
]

CH3_SRC = os.path.join(ROOT, "demo_ch3.cpp")
CH3_ERR_SRC = os.path.join(ROOT, "demo_ch3_errors.cpp")
CH3_ERROR_CASES = [
    ("CASE_COPY_MOVEONLY", "coll.push_back(m); — copying a move-only type"),
    ("CASE_DELETED_MOVE", "coll.push_back(std::move(n)); — calling a deleted move ctor"),
]

CH4_SRC = os.path.join(ROOT, "demo_ch4.cpp")
CH4_ERR_SRC = os.path.join(ROOT, "demo_ch4_errors.cpp")
CH4_ERROR_CASES = [
    ("CASE_NONCONST_LREF", "PersonNonConstRef p{\"Ben\", \"Cook\"}; — non-const T& cannot bind temporaries"),
    ("CASE_RREF_LVALUE", "PersonRRef p{name1, name2}; — T&& cannot bind named lvalues"),
    ("CASE_SLICING_ASSIGN", "geoRef = c2; — base assignment deleted to prevent slicing"),
]

CH5_SRC = os.path.join(ROOT, "demo_ch5.cpp")
CH5_ERR_SRC = os.path.join(ROOT, "demo_ch5_errors.cpp")
CH5_ERROR_CASES = [
    ("CASE_ASSIGN_TEMP", "MyType{} = a; — assigning to a temporary with &-qualified operator="),
    ("CASE_MIXED_QUAL", "void foo() &&; void foo() const; — mixing reference and no-ref qualifiers"),
]

CH6_SRC = os.path.join(ROOT, "demo_ch6.cpp")
CH6_ERR_SRC = os.path.join(ROOT, "demo_ch6_errors.cpp")
CH6_ERROR_CASES = [
    ("CASE_DELETED_MOVE", "SharedIntBroken other{std::move(si)}; — calling a deleted move ctor"),
    ("CASE_COPY_DISABLED_BY_MOVE", "SharedIntNoDefaultedCopy copy{si}; — copy deleted by declared moves"),
]

CH7_SRC = os.path.join(ROOT, "demo_ch7.cpp")
CH7_ERR_SRC = os.path.join(ROOT, "demo_ch7_errors.cpp")
CH7_ERROR_CASES = [
    ("CASE_OVERLOAD_NOEXCEPT", "virtual void foo(int) noexcept; virtual void foo(int); — overload differing only in noexcept"),
    ("CASE_OVERRIDE_NOEXCEPT", "void foo(int) override; — override giving up a base class's noexcept guarantee"),
    ("CASE_CONDITIONAL_OVERRIDE", "noexcept(sizeof(int) < 4) override — conditional noexcept that is looser than the base"),
]

CH8_SRC = os.path.join(ROOT, "demo_ch8.cpp")
CH8_ERR_SRC = os.path.join(ROOT, "demo_ch8_errors.cpp")
CH8_ERROR_CASES = [
    ("CASE_MOVE_FUNDAMENTAL", "std::move(i) = 42; — xvalue of a fundamental type cannot be assigned to"),
    ("CASE_ADDR_MOVE", "&std::move(s); — taking the address of an xvalue"),
    ("CASE_OVERLOAD_VAL_REF", "void f(X); void f(const X&); — ambiguity of pass-by-value and pass-by-reference"),
    ("CASE_RVRECURSE", "rvFunc(str); — passing a named rvalue-reference parameter as an lvalue"),
]

CH9_SRC = os.path.join(ROOT, "demo_ch9.cpp")
CH9_ERR_SRC = os.path.join(ROOT, "demo_ch9_errors.cpp")
CH9_ERROR_CASES = [
    ("CASE_CONST_T_RREF", "callFoo(const T&&) with an lvalue — const T&& is not a universal reference"),
    ("CASE_ALIAS_RREF", "ordinaryColl(v) — rvalue reference to a type alias rejects lvalues"),
    ("CASE_MOVE_IN_UNIVERSAL", "foo(std::move(arg)) inside T&& — unconditional std::move breaks lvalue forwarding"),
]

CH10_SRC = os.path.join(ROOT, "demo_ch10.cpp")
CH10_ERR_SRC = os.path.join(ROOT, "demo_ch10_errors.cpp")
CH10_ERROR_CASES = [
    ("CASE_MEMBER_RREF", "insert(coll, str) — typename T::value_type&& is an ordinary rvalue reference"),
    ("CASE_CLASS_TEMPLATE_RREF", "coll.insert(str) — T&& inside a class template is an ordinary rvalue reference"),
    ("CASE_EXPLICIT_T", "f<std::string>(s) — explicitly specifying T removes universality"),
    ("CASE_CONFLICT_DEDUCTION", "insert(coll, s) — conflicting deduction of T from vector<T>& and T&&"),
]

CH11_SRC = os.path.join(ROOT, "demo_ch11.cpp")
CH11_ERR_SRC = os.path.join(ROOT, "demo_ch11_errors.cpp")
CH11_ERROR_CASES = [
    ("CASE_ASSIGN_VECTOR_BOOL", "for (auto& elem : collB) — cannot bind non-const lvalue ref to vector<bool>'s proxy"),
    ("CASE_CONST_AUTO_RREF", "[](const auto&& arg) called with an lvalue — const auto&& is not universal"),
    ("CASE_EXPLICIT_AUTO", "callFoo<std::string>(s) — explicit template argument removes universality"),
]

CH12_SRC = os.path.join(ROOT, "demo_ch12.cpp")
CH12_ERR_SRC = os.path.join(ROOT, "demo_ch12_errors.cpp")
CH12_ERROR_CASES = [
    ("CASE_QUALIFIED_DECLTYPE_AUTO", "const decltype(auto)& da1{s}; — decltype(auto) cannot have qualifiers"),
    ("CASE_POINTER_DECLTYPE_AUTO", "decltype(auto)* da2{&s}; — decltype(auto) cannot be combined with *"),
    ("CASE_RETURN_RREF_AS_LVALUE", "return ret; — returning a named decltype(auto) local for an rvalue reference"),
]

CH13_SRC = os.path.join(ROOT, "demo_ch13.cpp")
CH13_ERR_SRC = os.path.join(ROOT, "demo_ch13_errors.cpp")
CH13_ERROR_CASES = [
    ("CASE_COPY_MOVEONLY", "MoveOnly copy{mo}; — copy constructor of a move-only type is deleted"),
    ("CASE_INITIALIZER_LIST", "vector<MoveOnly> coll{MoveOnly{}, MoveOnly{}}; — initializer_list requires copies"),
    ("CASE_BY_VALUE_ITERATION", "for (auto elem : coll) — iterating a move-only container by value"),
    ("CASE_SINK_LVALUE", "sinkByValue(mo); — copying an lvalue into a by-value sink"),
]

CH14_SRC = os.path.join(ROOT, "demo_ch14.cpp")
CH14_ERR_SRC = os.path.join(ROOT, "demo_ch14_errors.cpp")
CH14_ERROR_CASES = [
    ("CASE_COPY_MOVEONLY", "std::copy on move-only elements — requires copy assignment"),
    ("CASE_CTOR_WITHOUT_MOVE_ITER", "vector<MoveOnly> dst{src.begin(), src.end()}; — needs make_move_iterator"),
    ("CASE_MOVE_BACKWARD_BACKINSERTER", "std::move_backward with back_inserter — needs bidirectional output iterator"),
]

CH15_SRC = os.path.join(ROOT, "demo_ch15.cpp")
CH15_ERR_SRC = os.path.join(ROOT, "demo_ch15_errors.cpp")
CH15_ERROR_CASES = [
    ("CASE_COPY_UNIQUE_PTR", "coll.push_back(p); — copying a unique_ptr is disabled"),
    ("CASE_COPY_OSTREAM", "os << f; — IOStreams are neither copyable nor printable"),
    ("CASE_COPY_JTHREAD", "std::jthread t2{t}; — std::jthread is move-only"),
    ("CASE_CONST_OPTIONAL_MOVEONLY", "*std::move(const optional<unique_ptr>) — const&& cannot be moved"),
]

GLOSSARY_SRC = os.path.join(ROOT, "demo_glossary.cpp")
GLOSSARY_ERR_SRC = os.path.join(ROOT, "demo_glossary_errors.cpp")
GLOSSARY_ERROR_CASES = [
    ("CASE_INCOMPLETE_SIZEOF", "sizeof(Incomplete) — incomplete type has unknown size"),
    ("CASE_CONST_RVALUE_NOT_FORWARDING", "sink(const T&&) with lvalue — not a forwarding reference"),
    ("CASE_RETURN_RVALUE_REF_LVALUE", "return ref; (auto&& alias) — implicit move does not apply"),
]

INDEX_SRC = os.path.join(ROOT, "demo_index.cpp")
INDEX_ERR_SRC = os.path.join(ROOT, "demo_index_errors.cpp")
INDEX_ERROR_CASES = [
    ("CASE_CONST_MOVE_STILL_COPIES", "std::move(const MoveOnly) — const&& falls back to copy (deleted)"),
    ("CASE_INITIALIZER_LIST_MOVEONLY", "vector<MoveOnly>{MoveOnly{}, ...}; — initializer_list requires copies"),
    ("CASE_STD_MOVE_ONE_ARG", "std::move with 4 iterators — no such overload (3-iterator algorithm)"),
]

FRONT_SRC = os.path.join(ROOT, "demo_frontmatter.cpp")
FRONT_ERR_SRC = os.path.join(ROOT, "demo_frontmatter_errors.cpp")
FRONT_ERROR_CASES = [
    ("CASE_NARROWING_BRACE_INIT", "int i{42.3}; — brace initialization detects narrowing"),
    ("CASE_NARROWING_LIST_INIT", "vector<int> v{1, 2, 3.5}; — narrowing in list-initialization"),
    ("CASE_ERROR_COMMENT_MEANS_COMPILE_ERROR", "// ERROR convention: copying a unique_ptr fails to compile"),
]

_cache = {}


def compile_and_run(cmd, run_exe=True, timeout=60):
    comp = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if comp.returncode != 0:
        return False, comp.stderr, " ".join(cmd)
    if run_exe:
        exe = cmd[-1]
        run = subprocess.run([exe], capture_output=True, text=True, timeout=15)
        return run.returncode == 0, run.stdout + run.stderr, " ".join(cmd)
    return True, "(compiled successfully — no output)", " ".join(cmd)


def build_ch1(force=False):
    mtime = os.path.getmtime(CH1_SRC)
    if _cache.get("ch1_mtime") == mtime and not force:
        return _cache["ch1"]
    results = []
    with tempfile.TemporaryDirectory(prefix="move_ch1_") as tmp:
        for key, label, cmd in CH1_VARIANTS:
            exe = os.path.join(tmp, "demo_" + key)
            ok, out, full_cmd = compile_and_run(cmd + [CH1_SRC, "-o", exe])
            results.append({"key": key, "label": label, "ok": ok,
                            "output": out, "cmd": full_cmd})
    _cache["ch1_mtime"] = mtime
    _cache["ch1"] = results
    return results


def build_ch2(force=False):
    mtime = max(os.path.getmtime(CH2_SRC), os.path.getmtime(CH2_ERR_SRC))
    if _cache.get("ch2_mtime") == mtime and not force:
        return _cache["ch2"]
    with tempfile.TemporaryDirectory(prefix="move_ch2_") as tmp:
        exe = os.path.join(tmp, "demo_ch2")
        ok, out, cmd = compile_and_run(["g++", "-std=c++17", "-O0", CH2_SRC, "-o", exe])
        prog = {"key": "ch2_run", "label": "demo_ch2.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH2_ERROR_CASES:
            ecmd = ["g++", "-std=c++17", "-fsyntax-only", "-D" + case, CH2_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch2_mtime"] = mtime
    _cache["ch2"] = result
    return result


def build_ch3(force=False):
    mtime = max(os.path.getmtime(CH3_SRC), os.path.getmtime(CH3_ERR_SRC))
    if _cache.get("ch3_mtime") == mtime and not force:
        return _cache["ch3"]
    with tempfile.TemporaryDirectory(prefix="move_ch3_") as tmp:
        exe = os.path.join(tmp, "demo_ch3")
        ok, out, cmd = compile_and_run(["g++", "-std=c++17", "-O0", CH3_SRC, "-o", exe])
        prog = {"key": "ch3_run", "label": "demo_ch3.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH3_ERROR_CASES:
            ecmd = ["g++", "-std=c++17", "-fsyntax-only", "-D" + case, CH3_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch3_mtime"] = mtime
    _cache["ch3"] = result
    return result


def build_ch4(force=False):
    mtime = max(os.path.getmtime(CH4_SRC), os.path.getmtime(CH4_ERR_SRC))
    if _cache.get("ch4_mtime") == mtime and not force:
        return _cache["ch4"]
    with tempfile.TemporaryDirectory(prefix="move_ch4_") as tmp:
        exe = os.path.join(tmp, "demo_ch4")
        ok, out, cmd = compile_and_run(["g++", "-std=c++17", "-O0", CH4_SRC, "-o", exe])
        prog = {"key": "ch4_run", "label": "demo_ch4.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH4_ERROR_CASES:
            ecmd = ["g++", "-std=c++17", "-fsyntax-only", "-D" + case, CH4_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch4_mtime"] = mtime
    _cache["ch4"] = result
    return result


def build_ch5(force=False):
    mtime = max(os.path.getmtime(CH5_SRC), os.path.getmtime(CH5_ERR_SRC))
    if _cache.get("ch5_mtime") == mtime and not force:
        return _cache["ch5"]
    with tempfile.TemporaryDirectory(prefix="move_ch5_") as tmp:
        exe = os.path.join(tmp, "demo_ch5")
        ok, out, cmd = compile_and_run(["g++", "-std=c++17", "-O0", CH5_SRC, "-o", exe])
        prog = {"key": "ch5_run", "label": "demo_ch5.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH5_ERROR_CASES:
            ecmd = ["g++", "-std=c++17", "-fsyntax-only", "-D" + case, CH5_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch5_mtime"] = mtime
    _cache["ch5"] = result
    return result


def build_ch6(force=False):
    mtime = max(os.path.getmtime(CH6_SRC), os.path.getmtime(CH6_ERR_SRC))
    if _cache.get("ch6_mtime") == mtime and not force:
        return _cache["ch6"]
    with tempfile.TemporaryDirectory(prefix="move_ch6_") as tmp:
        exe = os.path.join(tmp, "demo_ch6")
        ok, out, cmd = compile_and_run(["g++", "-std=c++17", "-O0", CH6_SRC, "-o", exe])
        prog = {"key": "ch6_run", "label": "demo_ch6.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH6_ERROR_CASES:
            ecmd = ["g++", "-std=c++17", "-fsyntax-only", "-D" + case, CH6_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch6_mtime"] = mtime
    _cache["ch6"] = result
    return result


def build_ch7(force=False):
    mtime = max(os.path.getmtime(CH7_SRC), os.path.getmtime(CH7_ERR_SRC))
    if _cache.get("ch7_mtime") == mtime and not force:
        return _cache["ch7"]
    with tempfile.TemporaryDirectory(prefix="move_ch7_") as tmp:
        exe = os.path.join(tmp, "demo_ch7")
        ok, out, cmd = compile_and_run(["g++", "-std=c++17", "-O2", CH7_SRC, "-o", exe])
        prog = {"key": "ch7_run", "label": "demo_ch7.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH7_ERROR_CASES:
            ecmd = ["g++", "-std=c++17", "-fsyntax-only", "-D" + case, CH7_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch7_mtime"] = mtime
    _cache["ch7"] = result
    return result


def build_ch8(force=False):
    mtime = max(os.path.getmtime(CH8_SRC), os.path.getmtime(CH8_ERR_SRC))
    if _cache.get("ch8_mtime") == mtime and not force:
        return _cache["ch8"]
    with tempfile.TemporaryDirectory(prefix="move_ch8_") as tmp:
        exe = os.path.join(tmp, "demo_ch8")
        ok, out, cmd = compile_and_run(["g++", "-std=c++17", "-O0", CH8_SRC, "-o", exe])
        prog = {"key": "ch8_run", "label": "demo_ch8.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH8_ERROR_CASES:
            ecmd = ["g++", "-std=c++17", "-fsyntax-only", "-D" + case, CH8_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch8_mtime"] = mtime
    _cache["ch8"] = result
    return result


def build_ch9(force=False):
    mtime = max(os.path.getmtime(CH9_SRC), os.path.getmtime(CH9_ERR_SRC))
    if _cache.get("ch9_mtime") == mtime and not force:
        return _cache["ch9"]
    with tempfile.TemporaryDirectory(prefix="move_ch9_") as tmp:
        exe = os.path.join(tmp, "demo_ch9")
        ok, out, cmd = compile_and_run(["g++", "-std=c++20", "-O0", CH9_SRC, "-o", exe])
        prog = {"key": "ch9_run", "label": "demo_ch9.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH9_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-D" + case, CH9_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch9_mtime"] = mtime
    _cache["ch9"] = result
    return result


def build_ch10(force=False):
    mtime = max(os.path.getmtime(CH10_SRC), os.path.getmtime(CH10_ERR_SRC))
    if _cache.get("ch10_mtime") == mtime and not force:
        return _cache["ch10"]
    with tempfile.TemporaryDirectory(prefix="move_ch10_") as tmp:
        exe = os.path.join(tmp, "demo_ch10")
        ok, out, cmd = compile_and_run(["g++", "-std=c++20", "-O0", CH10_SRC, "-o", exe])
        prog = {"key": "ch10_run", "label": "demo_ch10.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH10_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-D" + case, CH10_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch10_mtime"] = mtime
    _cache["ch10"] = result
    return result


def build_ch11(force=False):
    mtime = max(os.path.getmtime(CH11_SRC), os.path.getmtime(CH11_ERR_SRC))
    if _cache.get("ch11_mtime") == mtime and not force:
        return _cache["ch11"]
    with tempfile.TemporaryDirectory(prefix="move_ch11_") as tmp:
        exe = os.path.join(tmp, "demo_ch11")
        ok, out, cmd = compile_and_run(["g++", "-std=c++20", "-O0", CH11_SRC, "-o", exe])
        prog = {"key": "ch11_run", "label": "demo_ch11.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH11_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-D" + case, CH11_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch11_mtime"] = mtime
    _cache["ch11"] = result
    return result


def build_ch12(force=False):
    mtime = max(os.path.getmtime(CH12_SRC), os.path.getmtime(CH12_ERR_SRC))
    if _cache.get("ch12_mtime") == mtime and not force:
        return _cache["ch12"]
    with tempfile.TemporaryDirectory(prefix="move_ch12_") as tmp:
        exe = os.path.join(tmp, "demo_ch12")
        ok, out, cmd = compile_and_run(["g++", "-std=c++20", "-O0", CH12_SRC, "-o", exe])
        prog = {"key": "ch12_run", "label": "demo_ch12.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH12_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-D" + case, CH12_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch12_mtime"] = mtime
    _cache["ch12"] = result
    return result


def build_ch13(force=False):
    mtime = max(os.path.getmtime(CH13_SRC), os.path.getmtime(CH13_ERR_SRC))
    if _cache.get("ch13_mtime") == mtime and not force:
        return _cache["ch13"]
    with tempfile.TemporaryDirectory(prefix="move_ch13_") as tmp:
        exe = os.path.join(tmp, "demo_ch13")
        ok, out, cmd = compile_and_run(["g++", "-std=c++20", "-O0", "-pthread", CH13_SRC, "-o", exe])
        prog = {"key": "ch13_run", "label": "demo_ch13.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH13_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-D" + case, CH13_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch13_mtime"] = mtime
    _cache["ch13"] = result
    return result


def build_ch14(force=False):
    mtime = max(os.path.getmtime(CH14_SRC), os.path.getmtime(CH14_ERR_SRC))
    if _cache.get("ch14_mtime") == mtime and not force:
        return _cache["ch14"]
    with tempfile.TemporaryDirectory(prefix="move_ch14_") as tmp:
        exe = os.path.join(tmp, "demo_ch14")
        ok, out, cmd = compile_and_run(["g++", "-std=c++20", "-O0", CH14_SRC, "-o", exe])
        prog = {"key": "ch14_run", "label": "demo_ch14.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH14_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-D" + case, CH14_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch14_mtime"] = mtime
    _cache["ch14"] = result
    return result


def build_ch15(force=False):
    mtime = max(os.path.getmtime(CH15_SRC), os.path.getmtime(CH15_ERR_SRC))
    if _cache.get("ch15_mtime") == mtime and not force:
        return _cache["ch15"]
    with tempfile.TemporaryDirectory(prefix="move_ch15_") as tmp:
        exe = os.path.join(tmp, "demo_ch15")
        ok, out, cmd = compile_and_run(
            ["g++", "-std=c++20", "-O0", "-pthread", CH15_SRC, "-o", exe])
        prog = {"key": "ch15_run", "label": "demo_ch15.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in CH15_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-pthread", "-D" + case, CH15_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["ch15_mtime"] = mtime
    _cache["ch15"] = result
    return result


def build_glossary(force=False):
    mtime = max(os.path.getmtime(GLOSSARY_SRC), os.path.getmtime(GLOSSARY_ERR_SRC))
    if _cache.get("glossary_mtime") == mtime and not force:
        return _cache["glossary"]
    with tempfile.TemporaryDirectory(prefix="move_glossary_") as tmp:
        exe = os.path.join(tmp, "demo_glossary")
        ok, out, cmd = compile_and_run(
            ["g++", "-std=c++20", "-O0", GLOSSARY_SRC, "-o", exe])
        prog = {"key": "glossary_run", "label": "demo_glossary.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in GLOSSARY_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-D" + case, GLOSSARY_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["glossary_mtime"] = mtime
    _cache["glossary"] = result
    return result


def build_index(force=False):
    mtime = max(os.path.getmtime(INDEX_SRC), os.path.getmtime(INDEX_ERR_SRC))
    if _cache.get("index_mtime") == mtime and not force:
        return _cache["index"]
    with tempfile.TemporaryDirectory(prefix="move_index_") as tmp:
        exe = os.path.join(tmp, "demo_index")
        ok, out, cmd = compile_and_run(
            ["g++", "-std=c++20", "-O0", "-pthread", INDEX_SRC, "-o", exe])
        prog = {"key": "index_run", "label": "demo_index.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in INDEX_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-D" + case, INDEX_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["index_mtime"] = mtime
    _cache["index"] = result
    return result


def build_frontmatter(force=False):
    mtime = max(os.path.getmtime(FRONT_SRC), os.path.getmtime(FRONT_ERR_SRC))
    if _cache.get("frontmatter_mtime") == mtime and not force:
        return _cache["frontmatter"]
    with tempfile.TemporaryDirectory(prefix="move_front_") as tmp:
        exe = os.path.join(tmp, "demo_frontmatter")
        ok, out, cmd = compile_and_run(
            ["g++", "-std=c++20", "-O0", FRONT_SRC, "-o", exe])
        prog = {"key": "front_run", "label": "demo_frontmatter.cpp — compiled & executed",
                "ok": ok, "output": out, "cmd": cmd}
        errors = []
        for case, label in FRONT_ERROR_CASES:
            ecmd = ["g++", "-std=c++20", "-fsyntax-only", "-D" + case, FRONT_ERR_SRC]
            eok, eout, full = compile_and_run(ecmd, run_exe=False)
            errors.append({"key": case, "label": label, "ok": eok,
                           "rejected": not eok, "output": eout, "cmd": full})
    result = {"program": prog, "errors": errors}
    _cache["frontmatter_mtime"] = mtime
    _cache["frontmatter"] = result
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)

    def _send(self, code, ctype, body):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            with open(INDEX, "rb") as f:
                self._send(200, "text/html; charset=utf-8", f.read())
        elif path in ("/api/run", "/api/run2", "/api/run3", "/api/run4", "/api/run5", "/api/run6", "/api/run7", "/api/run8", "/api/run9", "/api/run10", "/api/run11", "/api/run12", "/api/run13", "/api/run14", "/api/run15", "/api/run_glossary", "/api/run_index", "/api/run_frontmatter"):
            force = "recompile=1" in self.path
            try:
                if path == "/api/run2":
                    data = {"ok": True, "ch2": build_ch2(force=force)}
                elif path == "/api/run3":
                    data = {"ok": True, "ch3": build_ch3(force=force)}
                elif path == "/api/run4":
                    data = {"ok": True, "ch4": build_ch4(force=force)}
                elif path == "/api/run5":
                    data = {"ok": True, "ch5": build_ch5(force=force)}
                elif path == "/api/run6":
                    data = {"ok": True, "ch6": build_ch6(force=force)}
                elif path == "/api/run7":
                    data = {"ok": True, "ch7": build_ch7(force=force)}
                elif path == "/api/run8":
                    data = {"ok": True, "ch8": build_ch8(force=force)}
                elif path == "/api/run9":
                    data = {"ok": True, "ch9": build_ch9(force=force)}
                elif path == "/api/run10":
                    data = {"ok": True, "ch10": build_ch10(force=force)}
                elif path == "/api/run11":
                    data = {"ok": True, "ch11": build_ch11(force=force)}
                elif path == "/api/run12":
                    data = {"ok": True, "ch12": build_ch12(force=force)}
                elif path == "/api/run13":
                    data = {"ok": True, "ch13": build_ch13(force=force)}
                elif path == "/api/run14":
                    data = {"ok": True, "ch14": build_ch14(force=force)}
                elif path == "/api/run15":
                    data = {"ok": True, "ch15": build_ch15(force=force)}
                elif path == "/api/run_glossary":
                    data = {"ok": True, "glossary": build_glossary(force=force)}
                elif path == "/api/run_index":
                    data = {"ok": True, "index": build_index(force=force)}
                elif path == "/api/run_frontmatter":
                    data = {"ok": True, "frontmatter": build_frontmatter(force=force)}
                else:
                    data = {"ok": True,
                            "results": build_ch1(force=force),
                            "ch2": build_ch2(force=force),
                            "ch3": build_ch3(force=force),
                            "ch4": build_ch4(force=force),
                            "ch5": build_ch5(force=force),
                            "ch6": build_ch6(force=force),
                            "ch7": build_ch7(force=force),
                            "ch8": build_ch8(force=force),
                            "ch9": build_ch9(force=force),
                            "ch10": build_ch10(force=force),
                            "ch11": build_ch11(force=force),
                            "ch12": build_ch12(force=force),
                            "ch13": build_ch13(force=force),
                            "ch14": build_ch14(force=force),
                            "ch15": build_ch15(force=force),
                            "glossary": build_glossary(force=force),
                            "index": build_index(force=force),
                            "frontmatter": build_frontmatter(force=force)}
                self._send(200, "application/json; charset=utf-8",
                           json.dumps(data))
            except Exception as exc:  # noqa: BLE001
                self._send(500, "application/json; charset=utf-8",
                           json.dumps({"ok": False, "error": str(exc)}))
        elif path in ("/demo.cpp", "/demo_ch2.cpp", "/demo_ch2_errors.cpp",
                      "/demo_ch3.cpp", "/demo_ch3_errors.cpp",
                      "/demo_ch4.cpp", "/demo_ch4_errors.cpp",
                      "/demo_ch5.cpp", "/demo_ch5_errors.cpp",
                      "/demo_ch6.cpp", "/demo_ch6_errors.cpp",
                      "/demo_ch7.cpp", "/demo_ch7_errors.cpp",
                      "/demo_ch8.cpp", "/demo_ch8_errors.cpp",
                      "/demo_ch9.cpp", "/demo_ch9_errors.cpp",
                      "/demo_ch10.cpp", "/demo_ch10_errors.cpp",
                      "/demo_ch11.cpp", "/demo_ch11_errors.cpp",
                      "/demo_ch12.cpp", "/demo_ch12_errors.cpp",
                      "/demo_ch13.cpp", "/demo_ch13_errors.cpp",
                      "/demo_ch14.cpp", "/demo_ch14_errors.cpp",
                      "/demo_ch15.cpp", "/demo_ch15_errors.cpp",
                      "/demo_glossary.cpp", "/demo_glossary_errors.cpp",
                      "/demo_index.cpp", "/demo_index_errors.cpp",
                      "/demo_frontmatter.cpp", "/demo_frontmatter_errors.cpp"):
            with open(os.path.join(ROOT, path.lstrip("/")), "r", encoding="utf-8") as f:
                body = f.read()
            self._send(200, "text/plain; charset=utf-8",
                       "<pre>" + html.escape(body) + "</pre>")
        else:
            self._send(404, "text/plain; charset=utf-8", "Not found")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print("Precompiling live demo variants...", flush=True)
    build_ch1(force=True)
    build_ch2(force=True)
    build_ch3(force=True)
    build_ch4(force=True)
    build_ch5(force=True)
    build_ch6(force=True)
    build_ch7(force=True)
    build_ch8(force=True)
    build_ch9(force=True)
    build_ch10(force=True)
    build_ch11(force=True)
    build_ch12(force=True)
    build_ch13(force=True)
    build_ch14(force=True)
    build_ch15(force=True)
    build_glossary(force=True)
    build_index(force=True)
    build_frontmatter(force=True)
    print("Serving complete book + front matter summary on http://0.0.0.0:%d" % port, flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
