#!/usr/bin/env python3
"""Sanity-check every grader: it must give full marks to the reference solution and
must NOT give full marks to an empty / broken submission.

Usage:  python3 scripts/verify_graders.py        (Python 3.9+)
Exit status is non-zero if any check fails.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S08 = os.path.join(ROOT, "suites", "2026-08")
S10 = os.path.join(ROOT, "suites", "2026-10")
PY = sys.executable
failures = []


def run(args, cwd=None):
    p = subprocess.run([PY] + args, cwd=cwd, capture_output=True, text=True, timeout=600)
    return p.stdout + p.stderr


def score_line(out):
    """Return (got, max) from the first 'N/M' in the output."""
    m = re.search(r"TOTAL (\d+)/(\d+)", out) or re.search(r"(\d+)/(\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def check(label, got_max, want):
    ok = got_max == want
    print(f"{'OK  ' if ok else 'FAIL'} {label}: {got_max[0]}/{got_max[1]} (expected {want[0]}/{want[1]})")
    if not ok:
        failures.append(label)


def not_full(label, got_max):
    ok = got_max[0] is not None and got_max[0] < got_max[1] or got_max[0] == 0
    print(f"{'OK  ' if ok else 'FAIL'} {label}: {got_max[0]}/{got_max[1]} (must be below max)")
    if not ok:
        failures.append(label)


tmp = tempfile.mkdtemp(prefix="cmb-")
try:
    empty_py = os.path.join(tmp, "empty.py")
    open(empty_py, "w").close()
    garbage = os.path.join(tmp, "garbage.txt")
    open(garbage, "w").write("not a solution\n")
    empty_json = os.path.join(tmp, "empty.json")
    open(empty_json, "w").write("[]")
    empty_report = os.path.join(tmp, "report.md")
    open(empty_report, "w").write("")

    print("== 2026-08 ==")
    d = os.path.join(S08, "L1-extraction")
    check("L1 reference", score_line(run([f"{d}/grade.py", f"{d}/reference/L1_sonnet.txt"])), (16, 16))
    not_full("L1 garbage", score_line(run([f"{d}/grade.py", garbage])))

    d = os.path.join(S08, "L2-parse-duration")
    check("L2 reference", score_line(run([f"{d}/grade.py", f"{d}/reference/L2_sonnet.py"])), (36, 36))
    not_full("L2 empty", score_line(run([f"{d}/grade.py", empty_py])))

    d = os.path.join(S08, "L3-lru-bugfix")
    check("L3 reference", score_line(run([f"{d}/grade.py", f"{d}/reference/L3_sonnet.py", f"{d}/reference/L3_sonnet_report.md"])), (8, 8))
    not_full("L3 unfixed input file", score_line(run([f"{d}/grade.py", f"{d}/lru_buggy.py", empty_report])))
    not_full("L3 empty", score_line(run([f"{d}/grade.py", empty_py, empty_report])))

    d = os.path.join(S08, "D1-semver")
    check("D1 reference", score_line(run([f"{d}/grade.py", f"{d}/reference/D1_sonnet.py"])), (54, 54))
    not_full("D1 empty", score_line(run([f"{d}/grade.py", empty_py])))
    d1 = os.path.join(S08, "N1-semver-oneshot")
    check("N1 (delegates to D1) reference", score_line(run([f"{d1}/grade.py", f"{d}/reference/D1_sonnet.py"])), (54, 54))

    d = os.path.join(S08, "D2-evtpipe")
    r = os.path.join(tmp, "empty_pkg")
    os.makedirs(r)
    check("D2 fixed reference", score_line(run([f"{d}/grade.py", f"{d}/reference/fixed", empty_report])), (12, 12))
    check("D2 buggy package (expected 4/12)", score_line(run([f"{d}/grade.py", d, empty_report])), (4, 12))
    not_full("D2 empty dir (-I: do not pick up the buggy package from the script dir)", score_line(run(["-I", f"{d}/grade.py", r, empty_report])))

    d = os.path.join(S08, "D3-csv-summary")
    check("D3 reference", score_line(run([f"{d}/grade.py", f"{d}/reference/D3_sonnet.py", f"{d}/reference/D3_sonnet_report.md"])), (15, 15))
    not_full("D3 empty", score_line(run([f"{d}/grade.py", empty_py, empty_report])))

    d = os.path.join(S08, "D4-interpreter")
    check("D4 reference", score_line(run([f"{d}/grade.py", f"{d}/reference/D4_sonnet.py"])), (57, 57))
    not_full("D4 empty", score_line(run([f"{d}/grade.py", empty_py])))
    d4 = os.path.join(S08, "N4-interpreter-oneshot")
    check("N4 (delegates to D4) reference", score_line(run([f"{d4}/grade.py", f"{d}/reference/D4_sonnet.py"])), (57, 57))

    d = os.path.join(S08, "D5-count-subarrays")
    check("D5 reference", score_line(run([f"{d}/grade.py", f"{d}/reference/d5_ref.py"])), (16, 16))
    not_full("D5 empty", score_line(run([f"{d}/grade.py", empty_py])))

    d = os.path.join(S08, "H2-code-review")
    check("H2 reference (a model's 9/9 review)", score_line(run([f"{d}/grade.py", f"{d}/reference/H2_sonnet.json"])), (9, 9))
    not_full("H2 empty list", score_line(run([f"{d}/grade.py", empty_json])))

    print("== 2026-10 ==")

    def grade_json(path, wd):
        out = run([path, wd])
        j = json.loads(out)
        return (j["score"], j["max"])

    # simple-csv
    d = os.path.join(S10, "simple-csv")
    wd = os.path.join(tmp, "simple")
    shutil.copytree(os.path.join(d, "data"), os.path.join(wd, "data"))
    run([f"{d}/reference/solve.py", wd])
    check("simple reference", grade_json(f"{d}/grade.py", wd), (10, 10))
    shutil.rmtree(os.path.join(wd, "output"))
    not_full("simple no output", grade_json(f"{d}/grade.py", wd))

    # research-docs
    d = os.path.join(S10, "research-docs")
    wd = os.path.join(tmp, "research")
    os.makedirs(os.path.join(wd, "output"))
    shutil.copy(os.path.join(d, "reference", "answers.json"), os.path.join(wd, "output", "answers.json"))
    check("research reference", grade_json(f"{d}/grade.py", wd), (10, 10))
    shutil.rmtree(os.path.join(wd, "output"))
    not_full("research no output", grade_json(f"{d}/grade.py", wd))
    wd2 = os.path.join(tmp, "research_paren")
    os.makedirs(os.path.join(wd2, "output"))
    ans = json.load(open(os.path.join(d, "reference", "answers.json"), encoding="utf-8"))
    ans = {k: v + "（2026-02-12改定）" for k, v in ans.items()}
    json.dump(ans, open(os.path.join(wd2, "output", "answers.json"), "w", encoding="utf-8"), ensure_ascii=False)
    got = grade_json(f"{d}/grade.py", wd2)
    print(f"INFO research reference + trailing parenthetical note containing a date: {got[0]}/{got[1]} (strict grader; see README, Haiku 0/10 runs)")

    # logic-rule
    d = os.path.join(S10, "logic-rule")
    wd = os.path.join(tmp, "logic")
    os.makedirs(wd)
    shutil.copy(os.path.join(d, "test.csv"), wd)
    run([f"{d}/reference/solve.py", wd])
    check("logic reference", grade_json(f"{d}/grade.py", wd), (15, 15))
    shutil.rmtree(os.path.join(wd, "output"))
    not_full("logic no output", grade_json(f"{d}/grade.py", wd))
    os.makedirs(os.path.join(wd, "output"))
    with open(os.path.join(wd, "output", "predictions.csv"), "w") as f:
        f.write("x1,x2,x3,x4,y\n")
        for line in open(os.path.join(d, "test.csv")).read().split("\n")[1:]:
            if line.strip():
                a, b, c, e = map(int, line.split(","))
                f.write(f"{a},{b},{c},{e},{a + b}\n")
    not_full("logic wrong rule y=x1+x2 (recorded: 3/15)", grade_json(f"{d}/grade.py", wd))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print()
if failures:
    print("FAILED:", ", ".join(failures))
    sys.exit(1)
print("all grader checks passed")
