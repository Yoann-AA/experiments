"""M-25 / Repro-check: re-run a science script locally and compare to the CI capture.

The bench workflow (.github/workflows/bench.yml) commits stdout+stderr of each script to
docs/bench/actions/<script>.txt, with a header "# <script> on ubuntu-latest, <date>" and a
final /usr/bin/time line "wall ... s, max RSS ... KB". This tool re-runs the same script
here and reports IDENTIQUE / DIFFERE after removing the header, the wall/RSS line and
timing tokens ("x.xx s", "x ms", ...). Floating-point numbers can be compared with a
tolerance (--rtol/--atol); by default the comparison is exact after timing removal.

Usage:
    python tools/repro_check.py j05_shannon_rd
    python tools/repro_check.py j05 j17 j07 --rtol 1e-6
    python tools/repro_check.py j17 --args --sweep

Exit code: 0 if every script is IDENTIQUE, 1 if any DIFFERE, 2 on usage/setup error.
"""
import argparse
import os
import re
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # experiments/
SCIENCE = os.path.join(ROOT, "science")
REF_DIR = os.path.join(ROOT, "docs", "bench", "actions")

HEADER = re.compile(r"^#\s+\S+\s+on\s+\S+.*$")   # "# j05_shannon_rd on ubuntu-latest, ..."
WALL = re.compile(r"^wall\s+[\d.]+\s*s,\s*max RSS\s+\d+\s*KB\s*$")
TIME = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?\s*(?:ns|us|µs|ms|s)\b")
NUM = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")


def normalize(text):
    """Drop the CI header and the wall/RSS line, mask timing tokens, tidy line endings."""
    lines = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = line.rstrip()
        if HEADER.match(line) or WALL.match(line):
            continue
        lines.append(TIME.sub("<T>", line))
    while lines and not lines[-1]:
        lines.pop()
    return lines


def numbers_close(a, b, atol, rtol):
    return abs(a - b) <= atol + rtol * abs(b)


def line_match(ref, loc, atol, rtol):
    if ref == loc:
        return True
    if atol == 0 and rtol == 0:
        return False
    if NUM.split(ref) != NUM.split(loc):
        return False
    ref_nums, loc_nums = NUM.findall(ref), NUM.findall(loc)
    if len(ref_nums) != len(loc_nums):
        return False
    return all(numbers_close(float(a), float(b), atol, rtol)
               for a, b in zip(loc_nums, ref_nums))


def compare(ref_lines, loc_lines, atol, rtol, max_show):
    """Return (status, tolerated_count, diffs) with diffs = [(line_no, ref, local)]."""
    diffs, tolerated = [], 0
    for i in range(max(len(ref_lines), len(loc_lines))):
        ref = ref_lines[i] if i < len(ref_lines) else "<absent>"
        loc = loc_lines[i] if i < len(loc_lines) else "<absent>"
        if ref == loc:
            continue
        if ref != "<absent>" and loc != "<absent>" and line_match(ref, loc, atol, rtol):
            tolerated += 1
            continue
        if len(diffs) < max_show:
            diffs.append((i + 1, ref, loc))
        elif len(diffs) == max_show:
            diffs.append((i + 1, "...", "..."))
    status = "IDENTIQUE" if not diffs else "DIFFERE"
    return status, tolerated, diffs


def check(script, args, atol, rtol, max_show, timeout):
    ref_path = os.path.join(REF_DIR, script + ".txt")
    src = os.path.join(SCIENCE, script + ".py")
    if not os.path.isfile(ref_path):
        print(f"{script}: pas de reference CI ({ref_path})", file=sys.stderr)
        return 2
    if not os.path.isfile(src):
        print(f"{script}: script introuvable ({src})", file=sys.stderr)
        return 2

    cmd = [sys.executable, src] + args
    print(f"$ {' '.join(shlex.quote(c) for c in cmd)}")
    try:
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                              timeout=timeout, errors="replace")
    except subprocess.TimeoutExpired:
        print(f"  {script}: TIMEOUT apres {timeout}s")
        return 1
    local = proc.stdout + proc.stderr          # the CI file merges both (2>&1)

    with open(ref_path, encoding="utf-8", errors="replace") as f:
        ref_lines = normalize(f.read())
    loc_lines = normalize(local)

    status, tolerated, diffs = compare(ref_lines, loc_lines, atol, rtol, max_show)
    extra = f"  ({tolerated} ligne(s) egale(s) a la tolerance pres)" if tolerated else ""
    code = f"  [exit {proc.returncode}]" if proc.returncode else ""
    print(f"  CI: {len(ref_lines)} lignes | local: {len(loc_lines)} lignes{code}")
    print(f"  RESULTAT: {status}{extra}")
    for n, ref, loc in diffs:
        print(f"    ligne {n}:")
        print(f"      CI   : {ref}")
        print(f"      local: {loc}")
    print()
    return 0 if status == "IDENTIQUE" else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Repro-check local vs CI for science/ scripts.")
    ap.add_argument("scripts", nargs="+", help="script names under science/ (with or without .py)")
    ap.add_argument("--rtol", type=float, default=0.0, help="relative tolerance on numbers (default 0 = exact)")
    ap.add_argument("--atol", type=float, default=0.0, help="absolute tolerance on numbers (default 0 = exact)")
    ap.add_argument("--args", default="", help="extra arguments passed to every script, e.g. --args '--sweep'")
    ap.add_argument("--max-show", type=int, default=5, help="max differing lines printed per script")
    ap.add_argument("--timeout", type=int, default=600, help="seconds before a local run is killed")
    a = ap.parse_args(argv)

    extra = shlex.split(a.args)
    names = [s[:-3] if s.endswith(".py") else s for s in a.scripts]
    worst = 0
    for name in names:
        worst = max(worst, check(name, extra, a.atol, a.rtol, a.max_show, a.timeout))
    return worst


if __name__ == "__main__":
    sys.exit(main())
