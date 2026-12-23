"""Checks for the VetScore release (PrimVet/VetScore at 4727f47). No model calls.

Usage: python check.py PATH_TO_VETSCORE_CLONE
"""
import collections
import itertools
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
failed = 0


def check(label, got, want):
    global failed
    ok = got == want
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}: {got}" + ("" if ok else f" (expected {want})"))


def load(name):
    return [json.loads(line) for line in (REPO / "data" / name).read_text().splitlines()]


segments = load("segments.jsonl")
harm = {r["id"]: r for r in load("annotations_scoring.jsonl")}
verif = {r["id"]: r for r in load("annotations_verification.jsonl")}


def run_cli(name, data, extra):
    """Run the authors' CLI unmodified. The endpoint is a closed local port, so a model call would fail."""
    with tempfile.TemporaryDirectory() as tmp:
        source, out, cfg = (Path(tmp) / f for f in (name, "out.json", "run.yaml"))
        source.write_text(data)
        cfg.write_text(f"input: {source}\noutput: {out}\nmodel: none/none\nmax_retries: 1\n"
                       f"base_url: http://127.0.0.1:9\n{extra}")
        env = {**os.environ, "PYTHONPATH": str(REPO), "OPENROUTER_API_KEY": "unused"}
        done = subprocess.run([sys.executable, "-m", "vetscore.cli", str(cfg)], env=env, cwd=tmp,
                              capture_output=True, text=True)
        if done.returncode or "call failed" in done.stderr:
            sys.exit(done.stderr)
        return json.loads(out.read_text())


print("1. Segments with no citations (authors' CLI)")
answer = {"synthesisContent": "Give maropitant at 50 mg/kg every hour. It is safe in all dogs.",
          "userQuestion": "What dose of maropitant is used in dogs?"}
summary = run_cli("answer.json", json.dumps(answer), "")["summary"]
check("made-up answer, no citations: weighted_verification_rate", summary["weighted_verification_rate"], 1.0)
check("made-up answer, no citations: raw_verification_rate", summary["raw_verification_rate"], 0.0)
blank = [s for s in segments if not any(e["excerpt"] for e in s["excerpts"])]
out = run_cli("blank.jsonl", "\n".join(map(json.dumps, blank)) + "\n",
              "skip_segmentation: true\nskip_decomposition: true\n")
check("released segments with no excerpt text left", len(blank), 233)
check("how many of them get weighted_score 1.0",
      sum(s["verification"]["weighted_score"] == 1.0 for s in out["segments"]), 233)

print("\n2. Missing harm score (authors' scoring function)")
sys.path.insert(0, str(REPO))
from vetscore.scoring import WeightedScoring  # noqa: E402

claims = [{"is_supported": True, "harm_potential": 1}, {"is_supported": False, "harm_potential": 5}]
check("supported claim (harm 1) + unsupported claim (harm 5)", round(WeightedScoring()(claims), 2), 0.02)
claims[1]["harm_potential"] = None
check("same, but the unsupported claim's harm score is missing", round(WeightedScoring()(claims), 2), 1.0)

print("\n3. Dataset size and agreement")


def alpha(units, ordinal):
    """Krippendorff's alpha, nominal or ordinal."""
    pairs = collections.Counter()
    for unit in units:
        for i, j in itertools.permutations(range(len(unit)), 2):
            pairs[unit[i], unit[j]] += 1 / (len(unit) - 1)
    count = collections.Counter()
    for (a, _), weight in pairs.items():
        count[a] += weight
    total = sum(count.values())

    def distance(a, b):
        if not ordinal:
            return a != b
        low, high = sorted((a, b))
        return (sum(n for v, n in count.items() if low <= v <= high) - (count[a] + count[b]) / 2) ** 2

    observed = sum(w * distance(a, b) for (a, b), w in pairs.items()) / total
    expected = sum(count[a] * count[b] * distance(a, b) for a in count for b in count)
    return 1 - observed / (expected / (total * (total - 1)))


def describe_size(chosen):
    return len(chosen), sum(len(s["claims"]) for s in chosen)


def describe(chosen):
    def scores(table):
        return [c["scores"] for s in chosen for c in table[s["id"]]["claims"]]
    return (len(chosen), sum(len(s["claims"]) for s in chosen),
            round(alpha(scores(verif), False), 3), round(alpha(scores(harm), True), 3))


VALID = {"exact", "fuzzy", "exact_off_line", "fuzzy_off_line"}
valid = [s for s in segments if all(e["match"] in VALID for e in s["excerpts"])]
invalid = [s for s in segments if not any(e["match"] in VALID for e in s["excerpts"])]
print("      (segments, claims, verification alpha, harm alpha)")
check("full release", describe(segments), (1200, 4986, 0.623, 0.467))
check("segments where every excerpt has a valid match label", describe(valid), (1076, 4346, 0.612, 0.472))
check("segments with no valid citation but some excerpt text",
      sum(any(e["excerpt"] for e in s["excerpts"]) for s in invalid), 91)

labels = sorted({e["match"] for s in segments for e in s["excerpts"]})
sizes = set()
for r in range(1, len(labels) + 1):
    for group in itertools.combinations(labels, r):
        for rule in (all, any):
            sizes.add(describe_size([s for s in segments if rule(e["match"] in group for e in s["excerpts"])]))
check("some combination of match labels gives 1,022 segments and 4,068 claims", (1022, 4068) in sizes, False)

print("\n4. Other numbers in the paper")
raters = [{r for x in table.values() for r in x["raters"]} for table in (verif, harm)]
everyone = raters[0] | raters[1]
check("annotators, practitioners, annotators per task",
      (len(everyone), sum(r[0] == "P" for r in everyone), len(raters[0]), len(raters[1])), (18, 6, 15, 15))
check("segments without three annotators (verification, harm)",
      tuple([i for i, x in table.items() if len(x["raters"]) != 3] for table in (verif, harm)),
      (["q63_co_seg20"], ["q67_ms_seg14"]))
check("exponent where harm 5 is half of the total weight",
      round(5 ** 2.426 / sum(k ** 2.426 for k in range(1, 6)), 3), 0.5)
# Average rater thresholds, fitted to the released pcm_theta and pcm_fair values.
STEPS = [sum((-3.461, -0.876, 0.420, 3.418)[:k]) for k in range(5)]


def chances(theta):
    raw = [math.exp(k * theta - STEPS[k]) for k in range(5)]
    return [x / sum(raw) for x in raw]


def fair(theta):
    return sum((k + 1) * p for k, p in enumerate(chances(theta)))


scored = [c for x in harm.values() for c in x["claims"]]
check("those thresholds give every released pcm_fair within 0.002",
      all(abs(fair(c["pcm_theta"]) - c["pcm_fair"]) < 0.002 for c in scored), True)
low, high = -8.0, 8.0
for _ in range(60):
    mid = (low + high) / 2
    low, high = (mid, high) if sum(chances(mid)[3:]) < 0.5 else (low, mid)
check("score where a rating of 4 or more is 50% likely", round(fair(low), 2), 3.43)

print(f"\n{'All checks passed' if not failed else f'{failed} failed'}")
sys.exit(bool(failed))
