#!/usr/bin/env python3
"""Recounts numbers from the released files of CellularS2-Bench (arXiv 2601.12716v2).

  python3 check_cellulars2.py REPO_DIR      (clone of github.com/Chelsiehi/CellularS2, commit b98e881)

Standard library only. It reads the authors' files and runs no model.
"""
import glob, json, os, re, sys
from collections import Counter

R = sys.argv[1]; D = os.path.join(R, "Result/data/")


def load(f):
    d = json.load(open(f, encoding="utf-8"))
    return d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list))


def score2(name):
    d = load(D + name); k = sum(str(x["score"]) == "2" for x in d)
    return len(d), k, f"{k} / {len(d)} = {100 * k / len(d):.2f}%"


print("1. ConTester files")
lines = [x.strip() for x in open(os.path.join(R, "Related Benchmarks/constester.txt"), encoding="utf-8") if x.strip()]
orig = [(lines[i + 1], lines[i + 2], int(lines[i])) for i in range(0, len(lines), 3)]
files = {f[len(D):]: load(f) for f in sorted(glob.glob(D + "**/constester*.json", recursive=True))}
print("   pairs per file:", dict(Counter(len(v) for v in files.values())), "| original file:", len(orig))
full = {f: v for f, v in files.items() if len(v) == len(orig)}
same = [f for f, v in full.items() if [(x["sentence1"].strip(), x["sentence2"].strip(), x["gold"]) for x in v] == orig]
print(f"   full files with exactly the original pairs and labels: {len(same)} of {len(full)}")
print("   sample 333:", orig[332])
for f, v in full.items():
    acc = sum(x["gold"] == x["pred"] for x in v)
    if acc == len(v): print(f"   100% file {f}: sample 333 label {v[332]['gold']}, answer {v[332]['pred']}")

print("2. Qwen3-Plus on CCQA")
q = "qwen_stage3/ccqa_stage3_"
for n, f in (("Base", "base"), ("SpecFusion", "specfusion"), ("+SpecAnchor", "specfusion+specanchor"), ("Full", "ari")): print(f"   {n:12s}", score2(q + f + ".json")[2])
key = lambda x: (x["dataset"], x["id"])
print("   the two middle files have the same questions:", {key(x) for x in load(D + q + "specfusion.json")} == {key(x) for x in load(D + q + "specfusion+specanchor.json")})

print("3. Evidence, Claude Sonnet 5, +SpecAnchor, CCQA")
src = open(os.path.join(R, "Code/stage3-tfcc-specanchor-kg.py"), encoding="utf-8").read()
fn = src[src.index("def context_has_gold_clause"):]; fn = fn[:fn.index("\n\n\n")]
ns = {}; exec("from typing import *\n" + fn, ns); theirs = ns["context_has_gold_clause"]      # the authors' function, unchanged
d = load(D + "sonnet5/stage3_outputs_specfuion_specanchor/ccqa.json")
ids = lambda t: set(re.findall(r"(?:clause|table|figure)\s+([\w.\-]+)", str(t).lower()))
ctx = lambda x: [c for c in x["retrieved_contexts"] if c["clause_id"].strip()]
have = lambda x: {c["clause_id"].strip().lower() for c in ctx(x)}
n = len(d); pc = lambda k: f"{k} / {n} = {100 * k / n:.2f}%"
print("   marked correct in the file:               ", pc(sum(x["evidence_correct"] is True for x in d)))
print("   records with an empty clause_id:          ", sum(len(ctx(x)) < len(x["retrieved_contexts"]) for x in d))
print("   authors' function on the saved lists:     ", pc(sum(theirs(x["retrieved_contexts"], x["gold_evidence"]) for x in d)))
print("   the same without items with an empty id:  ", pc(sum(theirs(ctx(x), x["gold_evidence"]) for x in d)))
print("   all gold clause numbers retrieved:        ", pc(sum(ids(x["gold_evidence"]) <= have(x) for x in d)))
for x in d:
    if x["id"] == "CCQA-0007" and x["dataset"].startswith("4G"): print("   example CCQA-0007 | gold:", sorted(ids(x["gold_evidence"])), "| retrieved:", [c["clause_id"] for c in x["retrieved_contexts"]], "| evidence_correct:", x["evidence_correct"])

print("4. Claude Sonnet 5 on CCQA (paper: 19.37, 62.61, 67.12, 90.00)")
for f in ("base", "specfuion", "specfuion_specanchor", "specfuion_specanchor_kg"): print(f"   {f:26s}", score2(f"sonnet5/stage3_outputs_{f}/ccqa.json")[2])

print("5. DeepSeek vulnerability labeling")
z = [x["question"].strip() for x in load(D + "deepseek_stage3/multi_unit_stage3_ari.json")]
print(f"   records {len(z)}, different questions {len(set(z))}, records 51-100 equal 101-150: {z[50:100] == z[100:150]}")
print("   specifications:", dict(Counter(x[:9] for x in z)))
