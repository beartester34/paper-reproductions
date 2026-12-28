#!/usr/bin/env python3
"""Checks the EXHIB ranking notebook and the numbers printed in arXiv 2604.01554v2.

  python3 check_exhib.py REPO_DIR DB_DATASET5_TAR_GZ

REPO_DIR            clone of github.com/fan1192/EXHIB (commit 18e44f1)
DB_DATASET5_TAR_GZ  db_dataset5.tar.gz from Zenodo record 18488936

Needs numpy, pandas and scipy. No GPU, no IDA, no model run.
The scoring function is taken from the notebook itself, not rewritten.
"""
import json, os, re, sys, tarfile, warnings
from collections import defaultdict
import numpy as np, pandas as pd
import scipy.stats as stats
warnings.filterwarnings("ignore")

repo, tarball = sys.argv[1:3]
nb = json.load(open(os.path.join(repo, "Results/notebooks/MRR@10 and Recall@K.ipynb")))
cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
ns = dict(np=np, pd=pd, stats=stats, defaultdict=defaultdict)
exec(next(c for c in cells if c.startswith("def compute_ranking")), ns)
driver = next(c for c in cells if c.startswith("def compute_mrr_and_recall"))
METHOD = re.search(r"^\s*rank_method = '(\w+)'", driver, re.M).group(1)

with tarfile.open(tarball) as t:
    rd = lambda n: pd.read_csv(t.extractfile("Dataset-5/pairs/testing/" + n), index_col=0)
    pos, neg = rd("pos_rank_testing_Dataset-5.csv"), rd("neg_rank_testing_Dataset-5.csv")

KEY = ["idb_path_1", "fva_1"]


def score(p, n):
    a, b, r = pos.copy(), neg.copy(), {}
    a["sim"], b["sim"] = p, n
    ns["compute_ranking"](a, b, "m", r, METHOD)
    return float(r["XS"]["Recall@1"][0]), float(r["XS"]["MRR@10"][0])


print("1. Semantic ranking lists (Zenodo, db_dataset5)")
sizes = neg.groupby(KEY).size()
print(f"   positive pairs {len(pos)}, negatives {len(neg)}, distinct left functions {len(sizes)}")
print("   negatives per left function:", {int(k): int(v) for k, v in sizes.value_counts().sort_index().items()})

print(f"2. The notebook's own compute_ranking() on these lists (rank_method='{METHOD}')")
perfect = score(np.ones(len(pos)), np.zeros(len(neg)))
const = score(np.zeros(len(pos)), np.zeros(len(neg)))
rng = np.random.default_rng(0)
rand = np.array([score(rng.random(len(pos)), rng.random(len(neg))) for _ in range(200)])
print(f"   perfect model            Recall@1 {perfect[0]:.3f}  MRR@10 {perfect[1]:.3f}   (should be 1 and 1)")
print(f"   same score for all pairs Recall@1 {const[0]:.3f}  MRR@10 {const[1]:.3f}   (see the note on ties)")
print(f"   random scores, 200 runs  Recall@1 {rand[:,0].mean():.3f}  MRR@10 {np.median(rand[:,1]):.3f}   (chance is 0.010 and 0.029; MRR@10 is the median)")
inf = int(np.isinf(rand[:, 1]).sum())
print(f"   random runs with infinite MRR@10 (a rank of 0): {inf} of 200   (should be 0)")
print(f"   random runs with MRR@10 below Recall@1: {(rand[:,1] < rand[:,0] - 1e-12).sum()} of 200   (should be 0)")

print("3. Printed Semantic table: MRR@10 can never be below Recall@1")
T5 = dict(FCatalog=(.27, .28), FunctionSimSearch=(.18, .16), Asm2Vec=(.17, .11), Massarelli=(.14, .11),
          Gemini=(.33, .30), SAFE=(.30, .28), Zeek=(.17, .14), Trex=(.34, .33), HermesSim=(.21, .20))
bad = [m for m, (r, q) in T5.items() if q < r]
print(f"   below in {len(bad)} of {len(T5)} rows: {', '.join(bad)}")

print("4. Printed Obfuscation table against the paper's own Recall@K figure")
print("   MRR@10 >= R@1 + (R@5 - R@1)/5 + (R@10 - R@5)/10, with R@1 rounded down by 0.005")
# Recall@5 and Recall@10 are the curve points in figures/Recall_K_XOb_max.pdf (vector PDF, arXiv source)
T4 = dict(Trex=(.32, .32, .400, .500), Gemini=(.16, .25, .370, .495), FunctionSimSearch=(.11, .17, .250, .330),
          Massarelli=(.26, .43, .645, .810), SAFE=(.46, .46, .625, .760), Zeek=(.40, .40, .600, .800),
          Asm2Vec=(.16, .19, .235, .330), FCatalog=(.34, .38, .435, .495), HermesSim=(1., 1., 1., 1.))
for m, (r1, mrr, r5, r10) in T4.items():
    a = r1 - .005
    lo = a + (r5 - a) / 5 + (r10 - r5) / 10
    print(f"   {m:18s} printed {mrr:.2f}  at least {lo:.3f}  {'NOT POSSIBLE' if mrr + .005 < lo else 'ok'}")

print("5. Trex input in Models/Trex/NeuralNetwork/trex_inference.py")
src = open(os.path.join(repo, "Models/Trex/NeuralNetwork/trex_inference.py")).read()
exec(src[src.index("def transform"):src.index("@click.command")], ns)
out = ns["transform"](dict(code="push rbp mov", inst_pos_emb="0 0 1", op_pos_emb="0 1 0", arch_emb="x64 x64 x64"))
print("   byte1..byte4 for any function:", {k: out[k] for k in ("byte1", "byte2", "byte3", "byte4")})

print("6. Tot 100, FunctionSimSearch on Firmware: (106 + 28) / 7697 * 100 =", round((106 + 28) / 7697 * 100, 2), "(printed 0.37)")

print("Note on ties: rank_method='max' gives rank 1 to a tie for the highest score. This is separate from the bug,")
print("and fix.diff does not change it. With 'min', the same-score model gets 0.")

ok = min(perfect) > .999 and inf == 0 and (rand[:, 1] >= rand[:, 0] - 1e-12).all() and abs(rand[:, 0].mean() - 1 / 101) < .004
print("\nRESULT:", "FIXED (parts 1 and 2; parts 3 to 6 describe the paper)" if ok else "REPRODUCED")
