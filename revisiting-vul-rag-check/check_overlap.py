"""CVE overlap between the PairVul test set and the Vul-RAG knowledge base, and what it does to
the results of "Revisiting Vul-RAG" (arXiv 2606.04739v1).
Run in the root of a clone of hs-esslingen-it-security/revisiting-Vul-RAG. Reads files only. Python 3, no packages."""
import collections, glob, json, os, random, re

CWES = "264 119 125 200 362 401 416 787 476 20".split()
PAPER = [("DeepSeek-Coder-V2", "deepseek-coder-v2-instruct"), ("Qwen2.5-Coder-32B", "qwen2.5-coder-32b-instruct"),
         ("Qwen3-Coder-30B", "qwen3-coder-30b-instruct"), ("Qwen2.5-32B", "qwen2.5-32b-instruct"),
         ("DeepSeek-R1-32B", "deepseek-r1-32b"), ("QwQ-32B", "qwq-32b"), ("DeepSeek-R1-8B", "deepseek-r1-8b"),
         ("DeepSeek-R1-14B", "deepseek-r1-14b"), ("Qwen2.5-Coder-3B", "qwen2.5-coder-3b-instruct"),
         ("Qwen2.5-Coder-7B", "qwen2.5-coder-7b-instruct"), ("Qwen2.5-Coder-14B", "qwen2.5-coder-14b-instruct"),
         ("Qwen3-4B", "qwen3-4b-instruct"), ("Qwen3-8B", "qwen3-8b-instruct"),
         ("Qwen3-14B", "qwen3-14b-instruct"), ("Qwen3-30B", "qwen3-30b-instruct")]
OUT = "reproducibility_study_eval/output"

test, known = {}, {}
print("1. Test pairs whose CVE is also in the knowledge base of the same CWE")
for w in CWES:
    kb = {k["CVE_id"] for k in json.load(open(f"vulnerability_knowledge/linux_kernel_CWE-{w}_knowledge.json"))}
    rows = json.load(open(f"data/test/linux_kernel_CWE-{w}_testset.json"))
    for r in rows:
        test[w, r["id"]] = r["cve_id"]
        known[w, r["id"]] = r["cve_id"] in kb
    n = sum(known[w, r["id"]] for r in rows)
    print(f"   CWE-{w:4} {n:3} of {len(rows):3}")
print(f"   all      {sum(known.values()):3} of {len(known):3} = {100 * sum(known.values()) / len(known):.1f}%")

def load(folder):
    right, shown = {}, collections.Counter()
    for w in CWES:
        for x in json.load(open(glob.glob(f"{OUT}/{folder}__sum-{folder}/linux_kernel_CWE-{w}_result_*.json")[0])):
            key, b, a = (w, x["id"]), x["detect_result_before"], x["detect_result_after"]
            right[key] = b["final_result"] == 1 and a["final_result"] != 1
            if known[key]:
                for side in (b, a):
                    ids = [d["vul_knowledge"]["cve_id"] for d in side["detect_result"]]
                    shown["n"] += 1
                    shown["first"] += ids[:1] == [test[key]]
    return right, shown

def rate(keys, right):
    keys = list(keys)
    return sum(right[k] for k in keys) / len(keys)

def adjusted(keys, right):
    """Difference in accuracy inside each CWE, averaged with weights n1*n0/(n1+n0)."""
    c = collections.defaultdict(lambda: [0, 0, 0, 0])
    for k in keys:
        f = known[k]
        c[k[0]][2 * f] += 1
        c[k[0]][2 * f + 1] += right[k]
    num = den = 0
    for n0, r0, n1, r1 in c.values():
        if n0 and n1:
            weight = n0 * n1 / (n0 + n1)
            num += weight * (r1 / n1 - r0 / n0)
            den += weight
    return num / den

def interval(right, rounds=2000):
    """95% range of the adjusted difference when whole CVEs are resampled."""
    groups = collections.defaultdict(list)
    for k in right:
        groups[test[k]].append(k)
    groups, rng = list(groups.values()), random.Random(1)
    d = sorted(adjusted([k for g in rng.choices(groups, k=len(groups)) for k in g], right) for _ in range(rounds))
    return d[int(rounds * 0.025)], d[int(rounds * 0.975) - 1]

sq = lambda t: re.sub(r"\s+", "", t)
for w in CWES:
    kb = {(sq(k["code_before_change"]), sq(k["code_after_change"])) for k in json.load(open(f"vulnerability_knowledge/linux_kernel_CWE-{w}_knowledge.json"))}
    same = [r for r in json.load(open(f"data/test/linux_kernel_CWE-{w}_testset.json")) if (sq(r["code_before_change"]), sq(r["code_after_change"])) in kb]
    if same:
        print(f"   same code in both, CWE-{w}: {len(same)} pairs, ids {[r['id'] for r in same]}")
print("\n2. Pairwise accuracy, split by overlap (the paper gives 0.25 as the random baseline)")
print(f"   {'model':18} {'pairs':>5} {'all':>5} {'in KB':>6} {'not in KB':>9} {'diff':>6} {'same CWE':>8} {'95% range':>16}   same CVE is the first item shown")
up = below = clear = 0
means = []
store = {}
for name, folder in PAPER:
    right, shown = load(folder)
    store[name] = right
    i, o = rate((k for k in right if known[k]), right), rate((k for k in right if not known[k]), right)
    lo, hi = interval(right)
    up += i > o; below += o < 0.25; means.append((i, o)); clear += lo > 0
    print(f"   {name:18} {len(right):5} {rate(right, right):5.2f} {i:6.3f} {o:9.3f} {i - o:+6.3f} {adjusted(right, right):+8.3f} {lo:+7.3f} to {hi:+6.3f}   {shown['first']} of {shown['n']}")
print(f"   higher with overlap: {up} of {len(PAPER)} models; below 0.25 without overlap: {below} of {len(PAPER)}")
print(f"   95% range above zero: {clear} of {len(PAPER)}")
print(f"   mean over the models: in KB {sum(m[0] for m in means) / len(means):.3f}, not in KB {sum(m[1] for m in means) / len(means):.3f}")
every = {c for w in CWES for c in (k["CVE_id"] for k in json.load(open(f"vulnerability_knowledge/linux_kernel_CWE-{w}_knowledge.json")))}
print(f"   pairs not in the KB of their CWE, but in the KB of another CWE: {sum(not known[k] and test[k] in every for k in known)}")

print("\n3. Best and worst CWE per model")
best = worst = 0
for name, right in store.items():
    acc = {w: round(rate((k for k in right if k[0] == w), right), 4) for w in CWES}
    hi, lo = max(acc.values()), min(acc.values())
    best += acc["264"] == hi; worst += acc["20"] == lo
    print(f"   {name:18} best CWE-{'/'.join(w for w in CWES if acc[w] == hi):8} worst CWE-{'/'.join(w for w in CWES if acc[w] == lo):8} CWE-264 {acc['264']:.2f}  CWE-20 {acc['20']:.2f}")
print(f"   CWE-264 is best in {best} of {len(store)}, CWE-20 is worst in {worst} of {len(store)}")
