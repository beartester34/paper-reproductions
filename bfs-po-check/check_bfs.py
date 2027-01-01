"""python3 check_bfs.py   Makes every number of the rerun from base.csv and bfs-po.csv. Needs only Python 3, takes a few minutes.
Each test has the same weight. Length = thinking tokens, answers with unfinished thinking left out (the authors' rule).
Intervals: questions drawn again inside each test, both models together, 4,000 times."""
import csv, os, random
H = os.path.dirname(os.path.abspath(__file__)); S = ["gsm8k", "math-500", "amc2023", "mmlu-stem"]; M = ("base", "bfs-po"); NEED = dict(zip(S, (1, 2, 8, 1)))
mean = lambda v: sum(v) / len(v)
def read():
    D = {}
    for m in M:
        for r in csv.DictReader(open(f"{H}/{m}.csv")): D[m, r["test"], int(r["question"]), int(r["round"])] = (100 * int(r["correct"]), int(r["thinking_tokens"]), int(r["finished_thinking"]), int(r["percent_sign_case"]))
    return D
def count(D, keep=lambda s, k: True, fix=False, boot=0):
    V = {}; split = [0, 0]                                            # per question: sums of points, answers, tokens, finished
    for (m, s, i, k), (a, n, f, p) in D.items():
        if keep(s, k): v = V.setdefault((m, s), {}).setdefault(i, [0, 0, 0, 0]); v[0] += 100 if fix and p else a; v[1] += 1; v[2] += n if f else 0; v[3] += f
    Q = {s: sorted(V["base", s]) for s in S}
    for (m, s, i, k), x in D.items():
        if m == "base" and keep(s, k): y = D["bfs-po", s, i, k]; split[x[2] and y[2]] += (y[0] - x[0]) / sum(v[1] for v in V["base", s].values()) / 4
    def stat(ix):
        o = {}
        for m in M:
            for s in S: X = [V[m, s][i] for i in ix[s]]; n = sum(x[1] for x in X); o[m, s] = (sum(x[0] for x in X) / n, sum(x[2] for x in X) / sum(x[3] for x in X), 100 - 100 * sum(x[3] for x in X) / n, (sum(x[2] for x in X) + 4096 * (n - sum(x[3] for x in X))) / n)
        return o
    avg = lambda o, m, j: mean([o[m, s][j] for s in S]); gain = lambda o: avg(o, "bfs-po", 0) - avg(o, "base", 0); cut = lambda o, j=1: 100 - 100 * avg(o, "bfs-po", j) / avg(o, "base", j)
    o = stat(Q); rnd = random.Random(1); B = [stat({s: [rnd.choice(Q[s]) for _ in Q[s]] for s in S}) for _ in range(boot)]
    def ci(f): v = sorted(map(f, B)); return (round(v[int(.025 * len(v))], 1), round(v[int(.975 * len(v)) - 1], 1)) if v else None
    return dict(table={s: [round(o[m, s][j], d) for m in M for j, d in ((0, 1), (1, None), (2, 1))] for s in S}, average=[round(avg(o, m, j), d) for m in M for j, d in ((0, 1), (1, None), (2, 1))], gain=round(gain(o), 1), gain_interval=ci(gain), gains={s: round(o["bfs-po", s][0] - o["base", s][0], 1) for s in S}, shorter=round(cut(o), 1), shorter_interval=ci(cut), shorter_unfinished_as_4096=round(cut(o, 3), 1), from_unfinished_pairs=round(split[0], 1), from_finished_pairs=round(split[1], 1))
def main():
    D = read(); a = count(D, boot=4000)
    print("test: base correct %, thinking tokens, unfinished % | BFS-PO the same")
    for s in S: print(" ", s, a["table"][s][:3], "|", a["table"][s][3:])
    print("  average", a["average"][:3], "|", a["average"][3:])
    print("gain", a["gain"], a["gain_interval"], "| shorter by %", a["shorter"], a["shorter_interval"], "| with unfinished thinking counted as 4,096:", a["shorter_unfinished_as_4096"])
    print("points of the gain: pairs with an unfinished answer", a["from_unfinished_pairs"], "| pairs where both finished", a["from_finished_pairs"])
    n = count(D, keep=lambda s, k: k < NEED[s]); print("only the rounds the rules needed: gain", n["gain"], "shorter", n["shorter"])
    p = count(D, fix=True); c = {m: sum(v[3] for k, v in D.items() if k[0] == m) for m in M}
    print("right answers marked wrong for a percent sign:", c, "| counted as right: gain on GSM8K", a["gains"]["gsm8k"], "->", p["gains"]["gsm8k"], "| average gain", a["gain"], "->", p["gain"])
if __name__ == "__main__": main()
