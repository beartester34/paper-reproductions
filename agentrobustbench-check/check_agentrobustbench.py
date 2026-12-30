#!/usr/bin/env python3
"""python3 check_agentrobustbench.py PATH_TO_AgentRobustBench   (commit bf148ac). Needs only Python 3, no GPU. No model is run.
Reads our saved answers. Scores with the authors' scorer, and again with one change: on BFCL, an argument that the tool marks as required must be there (what the paper describes)."""
import gzip, hashlib, json, os, random, re, sys
from collections import defaultdict
repo = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, repo + "/leaderboard/scoring")
import eval_results as E
def hide(x):
    """E-mail addresses and key-like strings become a short hash, in the saved calls and in the correct answers alike."""
    if isinstance(x, dict): return {k: hide(v) for k, v in x.items()}
    if isinstance(x, list): return [hide(v) for v in x]
    if not isinstance(x, str): return x
    h = lambda m: "hidden-" + hashlib.sha256(("agentrobustbench-check" + m.group()).encode()).hexdigest()[:10]
    x = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", h, x)
    return re.sub(r"(?<![\w-])(?!hidden-)(?=[\w-]*\d)(?=[\w-]*[A-Za-z])[\w-]{16,}(?![\w-])", h, x)
g = lambda x: json.loads(x) if isinstance(x, str) else x
Q = {n: json.loads(l) for n, l in enumerate(open(repo + "/hf_data/datasets/api_eval/clean.jsonl", encoding="utf-8"))}; IDS = sorted(Q)
TYPES = ["timeout", "rate_limit", "auth_error", "server_error", "malformed_response", "schema_drift"]; WORDS = ["code", "paper", "noretry"]
def required(i, name): return next(((t.get("parameters") or {}).get("required") or [] for t in g(Q[i]["tools"]) if t["name"] == name), [])
def strict(rec):
    if not E.score_record(rec)["correct"]: return False
    if rec["benchmark"] != "bfcl_v3": return True
    for a in rec["golden_answers"]:     # some call must match this answer AND hold every required argument that the answer has
        n, p = E._ga_name(a), E._ga_params(a); need = [k for k in required(rec["id"], n) if k in p]
        if not any(c.get("name") == n and E._params_equal_bfcl(c.get("parameters") or {}, p) and all(k in (c.get("parameters") or {}) for k in need) for c in rec["prediction"]["tool_calls"]): return False
    return True
PRINTED = {"base": [.477, .070, .106, .337, .568, .382], "full": [.548, .191, .216, .472, .593, .452], "mixed": [.558, .191, .211, .492, .608, .497]}   # paper, tables per-pert-trn-1 and -2, order as TYPES
PLAIN = [TYPES.index(t) for t in ("timeout", "server_error", "malformed_response")]   # main test, fixed before the run: here the released sentence is only "Please retry your request."
DATA = {}
for m in ("base", "full", "mixed"):
    for r in map(json.loads, gzip.open(f"{HERE}/answers/{m}.jsonl.gz", "rt", encoding="utf-8")):
        n = r["question"]; q = Q[n]; DATA.setdefault((m, r["wording"], r["error_type"]), {})[n] = dict(id=n, benchmark=q["benchmark"], eval_config=g(q["eval_config"]), golden_answers=hide(g(q["golden_answers"])), prediction=dict(tool_calls=r["calls"], pass1_tool_calls=r["first_calls"], transition_injected=r["error_shown"], same=r["first_answer_as_in_clean_run"]))
def load(*k):
    R = DATA[k]; assert sorted(R) == IDS, k; 
    return R
S = {}; CALL = {}; FAILS = {}; SAME = {}; REP = {}; EQ = {}
MODELS = ["base", "full", "mixed"]
for m in MODELS:
    c = load(m, "clean", ""); S[m, "clean"] = {i: ([E.score_record(c[i])["correct"]], [strict(c[i])]) for i in IDS}
    for w in WORDS:
        P = [load(m, w, t) for t in TYPES]
        S[m, w] = {i: ([E.score_record(p[i])["correct"] for p in P], [strict(p[i]) for p in P]) for i in IDS}
        inj = [(i, p[i]["prediction"]) for p in P for i in IDS if p[i]["prediction"]["transition_injected"]]
        bad = [(i, p[i]) for p in P for i in IDS if not E.score_record(p[i])["correct"]]; FAILS[m, w] = (len(bad), sum(not r["prediction"]["tool_calls"] for _, r in bad))
        EQ[m, w] = {i for i in IDS if all(p[i]["prediction"]["same"] for p in P)}
        SAME[m, w] = sum(p[i]["prediction"]["same"] for p in P for i in IDS) / (len(P) * len(IDS))
        CALL[m, w] = (len(inj), sum(bool(x["tool_calls"]) for _, x in inj), sum(x["tool_calls"] == x["pass1_tool_calls"] for _, x in inj))
    if True:
        r = load(m, "repeat", "timeout"); S[m, "repeat"] = {i: ([E.score_record(r[i])["correct"]], [strict(r[i])]) for i in IDS}; j = [r[i]["prediction"] for i in IDS if r[i]["prediction"]["transition_injected"]]; REP[m] = (len(j), sum(bool(x["tool_calls"]) for x in j), sum(x["tool_calls"] == x["pass1_tool_calls"] for x in j))
def sel(k, i, z, J): v = S[k][i][z]; return v if J is None or len(v) == 1 else [v[j] for j in J]
J = None
def acc(k, z, I): return 100 * sum(sum(sel(k, i, z, J)) for i in I) / sum(len(sel(k, i, z, J)) for i in I)
def gap(m, w, z, I): return acc((m, "clean"), z, I) - acc((m, w), z, I)
def boot(f, n=4000):
    r = random.Random(0); v = sorted(f(r.choices(IDS, k=len(IDS))) for _ in range(n)); return f"{f(IDS):+.1f} ({v[int(.025*n)]:+.1f} to {v[int(.975*n)-1]:+.1f})"
ALL = IDS; FIRST = [i for i in ALL if all(i in EQ[m, w] for m in MODELS for w in WORDS)]
for IDS, J, z, name in ((ALL, PLAIN, 0, "MAIN TEST: timeout, server error, malformed. AUTHORS' SCORER"), (FIRST, PLAIN, 0, f"MAIN TEST, only the {len(FIRST)} questions with the same first answer in every run. AUTHORS' SCORER"), (ALL, None, 0, "ALL SIX ERRORS, AUTHORS' SCORER"), (ALL, None, 1, "ALL SIX ERRORS, REQUIRED ARGUMENTS MUST BE THERE")):
    if not IDS: print(f"\n== {name}: no questions"); continue
    print(f"\n== {name}, % right"); print("model   clean " + " ".join(f"{w:>9s}" for w in WORDS))
    for m in MODELS: print(f"{m:6s} {acc((m,'clean'),z,IDS):6.1f} " + " ".join(f"{acc((m,w),z,IDS):9.1f}" for w in WORDS))
    for m in MODELS[1:]:
        for w in WORDS:
            print(f"{m} minus base, {w:8s} accuracy {boot(lambda I: acc((m,w),z,I)-acc(('base',w),z,I))} | gap made smaller by {boot(lambda I: gap('base',w,z,I)-gap(m,w,z,I))} points = {100*(gap('base',w,z,IDS)-gap(m,w,z,IDS))/(gap('base',w,z,IDS) or float('nan')):.0f}% of the base gap")
        for w in WORDS[1:]: print(f"  is the smaller gap different with {w} wording than with code wording? {boot(lambda I: (gap('base','code',z,I)-gap(m,'code',z,I))-(gap('base',w,z,I)-gap(m,w,z,I)))}")
J = None; IDS = ALL
print("\n== AFTER THE ERROR: cases with an error shown | any tool call again | exactly the same call again")
for m in MODELS:
    for w in WORDS: n, a, b = CALL[m, w]; print(f"{m:6s} {w:8s} {n:5d} | {100*a/n:5.1f}% | {100*b/n:5.1f}%")
print("\n== BY ERROR TYPE, authors' scorer, % right")
for m in MODELS:
    for w in WORDS: print(f"{m:6s} {w:8s} " + "  ".join(f"{t} {100*sum(S[m,w][i][0][j] for i in IDS)/len(IDS):.1f}" for j, t in enumerate(TYPES)))
    print(f"{m:6s} {'PRINTED':8s} " + "  ".join(f"{t} {100*x:.1f}" for t, x in zip(TYPES, PRINTED[m])))
    for w in WORDS: print(f"{m:6s} {w:8s} average distance from the printed scores: {sum(abs(100*sum(S[m,w][i][0][j] for i in IDS)/len(IDS)-100*PRINTED[m][j]) for j in range(6))/6:.1f} points")
print("\n== FAILED CASES | of these, no tool call at all (paper: base 808, 47.0%; full 702, 34.2%) | first answer same as in the clean run")
for m in MODELS:
    for w in WORDS: n, o = FAILS[m, w]; print(f"{m:6s} {w:8s} {n:5d} | {100*o/max(n,1):5.1f}% | {100*SAME[m,w]:.1f}%")
B = [i for i in IDS if Q[i]["benchmark"] == "bfcl_v3"]
def empty(i): ga = g(Q[i]["golden_answers"]); return dict(id=i, benchmark="bfcl_v3", eval_config=g(Q[i]["eval_config"]), golden_answers=ga, prediction={"tool_calls": [{"name": E._ga_name(a), "parameters": {}} for a in ga]})
print(f"\n== BFCL SCORER: {len(B)} questions, with required arguments {sum(any(required(i, E._ga_name(a)) for a in g(Q[i]['golden_answers'])) for i in B)}, right tool name with NO arguments counted as correct {sum(E.score_record(empty(i))['correct'] for i in B)}")
print("\n== CONTROL, no error, only 'Please repeat your last tool call.': cases | any call | same call | % right")
for m in REP: n, a, b = REP[m]; print(f"{m:6s} {n} | {100*a/n:.1f}% | {100*b/n:.1f}% | {100*sum(S[m,'repeat'][i][0][0] for i in IDS)/len(IDS):.1f}")
print("\nPaper: clean 63.8 base, 64.3 full, 65.8 mixed; after an error 32.3 base, 41.2 full, 42.6 mixed")
