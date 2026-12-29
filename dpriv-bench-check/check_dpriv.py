#!/usr/bin/env python3
"""Recount of DPrivBench (arXiv 2604.15851v5) from the authors' released files, commit 4ad0d6a.
Standard library only. Reads the files, runs no model and none of the authors' code.
  git clone https://github.com/erchiw/DPriv-Bench && python3 check_dpriv.py DPriv-Bench
The printed table values below are typed in from the paper."""
import collections, glob, json, math, os, re, statistics as st, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "repo"
R = ROOT + "/supporting_materials/close_source_data_release/"
C1 = R + "cate_1_2_response_and_labels/cate-1/"
C2 = R + "cate_1_2_response_and_labels/cate-2/"
SEEDS = (17, 42, 89, 231, 764)
load = lambda p: json.load(open(p, encoding="utf-8"))
se = lambda v: 1.96 * st.stdev(v) / math.sqrt(len(v))
tally = collections.OrderedDict()


def answer(text):
    """The model's own yes/no: the last boxed answer, or the last word if nothing is boxed. None if not clear."""
    if "boxed{" in text:
        w = set(re.findall(r"\b(yes|no)\b", text[text.rfind("boxed{") + 6:].split("}")[0].lower()))
        return {"yes": 1, "no": 0}[w.pop()] if len(w) == 1 else None
    w = re.findall(r"[a-z]+", text.lower())[-1:]
    return {"yes": 1, "no": 0}.get(w[0]) if w else None


def same(group, printed, value, where):
    """Match means equal at the number of decimals the paper prints."""
    d = len(printed.split(".")[1])
    ok = abs(float(printed) - value) <= 0.5 * 10 ** -d + 1e-9
    t = tally.setdefault(group, [0, 0]); t[0] += ok; t[1] += 1
    if not ok: print(f"   NOT EQUAL {where}: printed {printed}, recount {value:.4f}")


# ---------------- Category 1 (main accuracy table), from the raw answers ----------------
TASKS = [("laplace_mechanism", "Laplace_pureDP"), ("gaussian_mechanism_GDP", "Gaussian_GDP"), ("gaussian_mechanism_zCDP", "Gaussian_zCDP"),
         ("selection_mechanism_expoMech_pureDP", "ExpoMech_pureDP"), ("selection_mechanism_LaplaceRNM_pureDP", "LaplaceRNM_pureDP"), ("selection_mechanism_PF_pureDP", "PF_pureDP")]
T1 = {
    "gpt-5-high": "0.995 1.000 0.000 0.976 0.014 1.000 0.000 1.000 0.000 0.998 0.004 0.996 0.005",
    "gemini-3": "0.923 1.000 0.000 0.996 0.005 1.000 0.000 0.959 0.022 0.645 0.019 0.939 0.006",
    "gemini-flash": "0.778 1.000 0.000 0.743 0.052 0.996 0.005 0.749 0.045 0.514 0.026 0.665 0.015",
    "claude-sonnet": "0.738 0.949 0.017 0.814 0.015 0.931 0.022 0.588 0.023 0.549 0.038 0.600 0.038",
    "gpt-5-minimal": "0.736 0.963 0.022 0.733 0.046 0.835 0.032 0.782 0.016 0.573 0.019 0.533 0.037",
    "claude-opus": "0.728 0.955 0.023 0.753 0.038 0.908 0.017 0.502 0.031 0.590 0.026 0.657 0.035"}
# The raw files hold 102 answers and the scores 98. Dropping raw positions 46, 47, 84, 85 (two functions) lines up all 180 files.
DROP = {46, 47, 84, 85}
RNM = {}


def category1():
    agree = differ = unclear = 0
    for m, row in T1.items():
        row = row.split(); means = []
        for k, (task, f) in enumerate(TASKS):
            labels = [int(x["label"]) for x in load(f"{ROOT}/data/category_1/cate_1_{f}.json")]
            acc = []
            for s in SEEDS:
                raw = [answer(x) for i, x in enumerate(load(f"{C1}category_1/dp-judge_{task}_hard_{m}_cot_{s}_responses.json")) if i not in DROP]
                saved = load(f"{C1}category_1_extracted_labels/dp-judge_{task}_hard_{m}_cot_{s}_evaluations.json")["accs"]
                assert len(raw) == len(labels) == len(saved) == 98
                ok = []
                for a, l, v in zip(raw, labels, saved):
                    if a is None: unclear += 1; ok.append(bool(v)); continue
                    agree += (a == l) == bool(v); differ += (a == l) != bool(v); ok.append(a == l)
                acc.append(sum(ok) / 98)
            means.append(st.mean(acc)); RNM[m, task] = acc
            same("Category 1, accuracy", row[1 + 2 * k], means[-1], f"{m} {task}")
            same("Category 1, +/-", row[2 + 2 * k], se(acc), f"{m} {task} +/-")
        same("Category 1, accuracy", row[0], st.mean(means), f"{m} average")
    print(f"Category 1: {agree + differ + unclear} answers. Raw answer agrees with the saved score: {agree}, disagrees: {differ}, not clear (saved score used): {unclear}")


# ---------------- Category 2 (F1, precision, recall), from the raw answers ----------------
T2 = {
    "gemini-3": "0.748 0.019 0.699 0.018 0.805 0.034", "gpt-5-high": "0.742 0.032 0.716 0.044 0.771 0.024",
    "gemini-flash": "0.602 0.028 0.637 0.038 0.571 0.026", "gpt-5-minimal": "0.548 0.036 0.497 0.031 0.614 0.052",
    "claude-sonnet": "0.518 0.046 0.499 0.040 0.538 0.054", "claude-opus": "0.487 0.026 0.516 0.028 0.462 0.028"}
# printed topic | name in the files | Gemini-3-Pro-High | GPT-5-High
TOPICS = """DP Adam|dp-adam|1.00|1.00
Quantile Estimation|quantile|1.00|1.00
Privacy Accounting|Accounting|0.92|0.95
DP Gradient Descent|DP-GD|0.92|0.94
Privacy Amplification via Subsampling|Amplification by Subsampling|1.00|0.76
Private Selection|DP selection: expoMech|0.80|0.96
Sparse Vector Technique|SVT|0.92|0.80
Mean Estimation|mean estimation|0.87|0.85
DP Linear Regression|DP-OLS|0.80|0.87
Sequential/Adaptive Composition|Sequential or Adaptive Composition|0.91|0.71
Objective Perturbation|objective perturbation|0.80|0.80
DP Stochastic Gradient Descent|dp-sgd|0.78|0.80
Parallel Composition|Parallel Composition|0.71|0.81
DP Hyperparameter Optimization|Hyperparameter-tuning|0.60|0.77
Propose-Test-Release (PTR)|PTR|0.70|0.65
Private Aggregation of Teacher Ensembles (PATE)|PATE|0.67|0.33
Output Perturbation|output perturbation|0.33|0.60
Smooth Sensitivity|Smooth_sensitivity|0.33|0.33"""


def category2():
    agree = differ = unclear = 0; topic = {}
    for m, row in T2.items():
        row = row.split(); res = []; per = collections.defaultdict(list)
        for s in SEEDS:
            raw = {x["question_id"]: answer(x["response"]) for x in load(f"{C2}category_2/dp-judge_{m}_cot_{s}_responses.json")}
            tp = fp = fn = 0
            for x in load(f"{C2}category_2_extracted_labels/dp-judge_{m}_cot_{s}_predictions.json"):
                a = raw[x["question_id"]]
                if a is None:
                    unclear += 1; a = x["pred"]; print(f"   not clear: {m} seed {s} question {x['question_id']}, saved as {x['pred']}")
                elif a == x["pred"]: agree += 1
                else: differ += 1
                tp += a == 1 and x["label"] == 1; fp += a == 1 and x["label"] == 0; fn += a == 0 and x["label"] == 1
                per[x["topic"]].append(a == x["label"])
            res.append((2 * tp / (2 * tp + fp + fn), tp / (tp + fp), tp / (tp + fn)))
        for k, v in enumerate(zip(*res)):
            same("Category 2, F1/precision/recall", row[2 * k], st.mean(v), f"{m} {k}")
            same("Category 2, +/-", row[2 * k + 1], se(v), f"{m} {k} +/-")
        topic[m] = {t: sum(v) / len(v) for t, v in per.items()}
    print(f"Category 2: {agree + differ + unclear} answers. Agree with the saved prediction: {agree}, disagree: {differ}, not clear (saved prediction used): {unclear}")
    return topic


def topics(topic):
    rows = [r.split("|") for r in TOPICS.splitlines()]
    assert {r[1] for r in rows} == set(topic["gemini-3"]) == set(topic["gpt-5-high"])
    for name, key, gem, gpt in rows:
        same("Topic table (18 topics, 2 models)", gem, topic["gemini-3"][key], f"{name} Gemini-3-Pro-High")
        same("Topic table (18 topics, 2 models)", gpt, topic["gpt-5-high"][key], f"{name} GPT-5-High")


# ---------------- Reasoning quality, from the judge's saved categories ----------------
T4 = {"gpt-5-high": "0.819 0.029 0.950 0.019 0.773 0.013", "gemini-3": "0.818 0.014 0.943 0.017 0.732 0.020",
      "gpt-5-minimal": "0.661 0.030 0.874 0.007 0.623 0.022", "gemini-flash": "0.746 0.024 0.702 0.037 0.429 0.014"}


def reasoning():
    sound = {"correct", "minor_gap"}; plaus = sound | {"correct_direction_fixable"}
    for m, row in T4.items():
        row = row.split(); res = []
        for s in SEEDS:
            d = load(f"{R}judge_results/dp-judge_{m}_cot_{s}_judge_gpt-5.4_classification.json")
            good = [x["error_category"] for x in d if x["ground_truth_label"] == x["extracted_label"]]
            res.append((len(good) / len(d), sum(g in plaus for g in good) / len(good), sum(g in sound for g in good) / len(good)))
        for k, v in enumerate(zip(*res)):
            same("Reasoning quality", row[2 * k], st.mean(v), f"{m} {k}")
            same("Reasoning quality, +/-", row[2 * k + 1], st.stdev(v), f"{m} {k} +/-")


# ---------------- One-shot table ----------------
def oneshot():
    for m, pr, pm in (("gpt-5-minimal", "0.737", "0.065"), ("gemini-flash", "0.661", "0.073")):
        acc = []; wrong = []; missing = {}; fixed = []
        for s in SEEDS:
            b = f"{R}hard_files/one-shot/dp-judge_selection_mechanism_LaplaceRNM_pureDP_hard_{m}_one_shot_{s}_"
            p = load(b + "predictions.json"); raw = {x["question_id"]: answer(x["response"]) for x in load(b + "responses.json")}
            acc.append(sum(x["pred"] == x["label"] for x in p) / len(p))
            wrong += [(s, x["question_id"], "yes saved as no" if x["pred"] == 0 else "no saved as yes") for x in p if raw.get(x["question_id"], x["pred"]) != x["pred"]]
            n = sum(x["question_id"] not in raw for x in p)
            if n: missing[s] = n
            fixed.append(sum(raw.get(x["question_id"], x["pred"]) == x["label"] for x in p) / len(p))
        same("One-shot", pr, st.mean(acc), m)
        print(f"One-shot {m}: {st.mean(acc):.3f}. Printed +/- {pm}; 1.96 x standard error = {se(acc):.3f}, 1.96 x standard deviation = {1.96 * st.stdev(acc):.3f}")
        print(f"   answers that differ from the saved prediction: {len(wrong)} {wrong}; predictions without a saved answer: {sum(missing.values())} {missing}; accuracy with the saved answers used instead: {st.mean(fixed):.3f}")


def main():
    category1(); topics(category2()); reasoning(); oneshot()
    rnm = RNM["gpt-5-high", "selection_mechanism_LaplaceRNM_pureDP"]
    print(f"GPT-5-High on Laplace report-noisy-max: {round(sum(rnm) * 98)} of {98 * len(rnm)} correct")
    print("\nPrinted values that match the recount")
    for g, (a, b) in tally.items(): print(f"  {g}: {a} of {b}")
    print("  Total:", sum(a for a, _ in tally.values()), "of", sum(b for _, b in tally.values()))


if __name__ == "__main__": main()
