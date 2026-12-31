"""Numbers of the SwAP check, from original.csv and swap.csv. Python 3 only: python3 check_swap.py"""
import csv, os, random
from statistics import mean
H = os.path.dirname(os.path.abspath(__file__)); S = ["math500", "amc23", "aime2024", "aime2025"]
def load(name, limit=10**9):
    q = {s: {} for s in S}
    for r in csv.DictReader(open(f"{H}/{name}.csv")):
        n = int(r["tokens"]); q[r["test"]].setdefault(int(r["question"]), []).append((100 * int(r["correct"]) * (n <= limit), min(n, limit), int(r["round"])))
    return {s: [(mean(a for a, _, _ in v), mean(n for _, n, _ in v)) for _, v in sorted(q[s].items())] for s in S}, {s: len(q[s][min(q[s])]) for s in S}
def show(title, limit=10**9):
    (B, K), (W, _) = load("original", limit), load("swap", limit); print("==", title)
    for s in S: print(f"{s:9s} {len(B[s]):3d} questions x {K[s]} answers | original {mean(a for a, _ in B[s]):.1f}% {mean(n for _, n in B[s]):,.0f} tokens | SwAP {mean(a for a, _ in W[s]):.1f}% {mean(n for _, n in W[s]):,.0f} tokens")
    def stat(ix):
        a = lambda R, j: [mean(R[s][i][j] for i in ix[s]) for s in S]
        return mean(a(W, 0)) - mean(a(B, 0)), 100 - 100 * mean(a(W, 1)) / mean(a(B, 1))
    r = random.Random(1); v = [stat({s: [r.randrange(len(B[s])) for _ in B[s]] for s in S}) for _ in range(4000)]; g, c = stat({s: range(len(B[s])) for s in S}); q = [sorted(x[j] for x in v) for j in (0, 1)]
    print(f"average of the four: gain {g:+.1f} points (95% {q[0][99]:+.1f} to {q[0][3899]:+.1f}) | answers {c:.1f}% shorter (95% {q[1][99]:.1f} to {q[1][3899]:.1f})")
show("the rerun, limit 32,768 tokens")
show("the same answers cut at 16,384 tokens (a longer answer counts as wrong)", 16384)
