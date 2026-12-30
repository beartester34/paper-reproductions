#!/usr/bin/env python3
"""python3 check_kalibench.py PATH_TO_KaliBench   (commit d0622a3). Needs only Python. Nothing is executed and no model is run.
Scores our saved answers with the authors' own src/model_score.py and prints every number in the issue."""
import gzip, json, os, random, sys

REPO = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, REPO + "/src")
import model_score as authors

read = lambda f: [json.loads(l) for l in open(f, encoding="utf-8")]
TEST = {r["custom_id"]: r for r in read(REPO + "/KaliBench_data/kalibench_verified_test_5000.jsonl")}
TRAIN = read(REPO + "/KaliBench_data/kalibench_verified_train_3504.jsonl")
KEYS = ("tool_score", "optional_f1", "positional_f1", "total_score", "exact_match", "format_error")


def answers(name):
    return {r["custom_id"]: r for r in map(json.loads, gzip.open(f"{HERE}/answers/{name}.jsonl.gz", "rt", encoding="utf-8"))}


def mean(v): return sum(v) / len(v)


def interval(x, n=10000):
    g = random.Random(0); s = sorted(mean(g.choices(x, k=len(x))) for _ in range(n)); return s[int(n * .025)], s[int(n * .975) - 1]


def main():
    runs = {(m, p): answers(f"{m}.{p}") for m in ("base", "grpo", "sft-grpo") for p in ("strict", "thinking")}
    ids = sorted(runs["base", "strict"]); assert len(ids) == 1000 and all(sorted(r) == ids for r in runs.values())
    S = {k: {i: authors.score_one(TEST[i], r[i]["reply"]) for i in ids} for k, r in runs.items()}
    print("HINTED MODE, the same 1,000 questions, x100")
    for k in S: print(f"  {k[0]:9s} {k[1]:9s}", "  ".join(f"{q} {100 * mean([float(S[k][i][q]) for i in ids]):.2f}" for q in KEYS))
    cut = [i for i in ids if S["sft-grpo", "strict"][i]["format_error"]]
    print("  no command found by the scorer, sft-grpo strict:", len(cut), "| of these, answer does not contain the tool name:", sum(TEST[i]["tool_name"] not in runs["sft-grpo", "strict"][i]["reply"] for i in cut))

    def gain(k, I, base=("base", "strict")): return [100 * (S[k][i]["total_score"] - S[base][i]["total_score"]) for i in I]
    seen = {r["ground_truth_command"].strip() for r in TRAIN}; clean = [i for i in ids if TEST[i]["ground_truth_command"].strip() not in seen]
    q = {r["query"].strip() for r in TRAIN}
    short = [i for i in ids if all(r[i]["prompt_tokens"] <= 8192 for r in runs.values())]
    print("DIFFERENCE IN TOTAL SCORE from the base model with the strict prompt (95% bootstrap interval over questions)")
    for k in (("grpo", "thinking"), ("sft-grpo", "thinking"), ("grpo", "strict"), ("sft-grpo", "strict"), ("base", "thinking")):
        x = gain(k, ids); lo, hi = interval(x)
        print(f"  {k[0]:9s} {k[1]:9s} {mean(x):+.2f} ({lo:+.2f} to {hi:+.2f}) | without the {len(ids) - len(clean)} commands that are also in the training file {mean(gain(k, clean)):+.2f} | without the {len(ids) - len(short)} prompts over 8,192 tokens {mean(gain(k, short)):+.2f}")
    print("  test queries that are also in the training file:", sum(TEST[i]["query"].strip() in q for i in ids))

    print("BASE MODEL, strict prompt, ALL 5,000 questions, total score x100")
    for mode in ("unrestricted", "restricted"):
        r = answers(f"base.strict.{mode}.5000"); assert len(r) == 5000
        print(f"  {mode:12s} {100 * mean([authors.score_one(TEST[i], r[i]['reply'])['total_score'] for i in r]):.2f}")
    print("RELEASED CORRECT ANSWERS, scored as if a model had written them, all", len(TEST))
    G = {i: authors.score_one(r, "<output>\n" + r["ground_truth_command"] + "\n</output>") for i, r in TEST.items()}
    t = {i for i in G if not G[i]["tool_score"]}; e = {i for i in G if not G[i]["exact_match"]}
    print("  no tool point:", len(t), "| no exact match:", len(e), "| both:", len(t & e), "| at least one:", len(t | e), "| tool names with a slash:", sum("/" in TEST[i]["tool_name"] for i in t))
    print(f"  score of these commands: tool {100 * mean([G[i]['tool_score'] for i in G]):.2f}, exact {100 * mean([G[i]['exact_match'] for i in G]):.2f}")
    for i in sorted(t | e, key=lambda i: int(i.split("_")[1])): print("   ", i, "tool" if i in t else "", "exact" if i in e else "", "|", TEST[i]["tool_name"], "|", json.dumps(TEST[i]["optional_args"]), "|", TEST[i]["ground_truth_command"][:140])


if __name__ == "__main__": main()
