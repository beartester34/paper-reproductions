"""Rerun the three judge analyses and compare them with the paper.

Usage: python3 check.py PATH_TO_AUTHORS_REPO
Needs the numpy and scipy versions in requirements.txt. No model calls.
Exits 1 if anything differs.
"""
import json
import math
import re
import subprocess
import sys
from pathlib import Path

NUM = r"([+-]?\d+(?:\.\d+)?)"
# judge, script, main result (PAG), p, sign-rule matches, committed result file
JUDGES = [
    ("Claude Opus 4.8", "analysis/analyze.py", 0.085, 0.684, None, None),
    ("GPT-5.6 Sol", "second_judge/analyze_sol.py", -0.318, 0.0293, 8,
     "second_judge/results/analysis_sol.json"),
    ("GPT-4.1", "third_judge/analyze_gpt41.py", 0.080, 0.281, 3,
     "third_judge/results/analysis_gpt41.json"),
]
failed = False


def report(name, value, expected):
    global failed
    ok = value == expected
    failed |= not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name:<42} {value!s:>7}  (expected {expected})")


def same(a, b):
    """Equal, allowing for the last digits of a float."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, float) and isinstance(b, float):
        return (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    return a == b


def main():
    repo = Path(sys.argv[1]).resolve()
    for judge, script, pag, p, matches, saved in JUDGES:
        before = json.loads((repo / saved).read_text()) if saved else None
        out = subprocess.run([sys.executable, script], cwd=repo, text=True,
                             capture_output=True, check=True).stdout
        line = next(x for x in out.splitlines() if x.startswith("PRIMARY PAG_weak"))
        got_pag = float(re.search(r"(?:mean|:) *" + NUM, line.split("PAG_weak", 1)[1]).group(1))
        got_p = float(re.search(r"p ?= ?" + NUM, line).group(1))
        report(f"{judge}: main result", got_pag, pag)
        report(f"{judge}: p-value", float(f"{got_p:.3g}"), p)
        if matches is not None:
            signs = [x for x in out.splitlines() if " pred " in x and " obs " in x]
            report(f"{judge}: sign rule applies", len(signs), matches)
            report(f"{judge}: sign rule holds", sum(x.endswith(" MATCH") for x in signs), matches)
            report(f"{judge}: same as authors' saved file",
                   same(before, json.loads((repo / saved).read_text())), True)
    print("RESULT:", "FAIL" if failed else "PASS")
    return failed


if __name__ == "__main__":
    sys.exit(main())
