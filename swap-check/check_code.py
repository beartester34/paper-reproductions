"""Runs the authors' own lines (cut out of their files, not retyped) on small made-up inputs and compares with the paper's formulas."""
import ast, re, sys, json, textwrap, yaml, numpy as np, torch
repo = sys.argv[1]; out = {}
kw = yaml.safe_load(open(repo + "/swap/configs/swap_1_5b.yaml"))["reward_model"]["reward_kwargs"]
S = open(repo + "/verl/workers/reward_manager/step_pos_reward.py").read(); L = S.splitlines()
class O: pass
o = O(); o.__dict__.update({k: kw[k] for k in ("max_token_len", "step_len_penalty_max_per_step", "step_len_penalty_coef", "step_reward_weight", "step_penalty_weight")})
# 1 target length: median of correct answers of 300, 500 and 700 tokens (paper: 500)
line = [l for l in L if "floor on the reference length" in l]; assert len(line) == 1
d = {"self": o, "avg_len": float(np.median([300, 500, 700]))}; exec(line[0].strip(), d); out["target for a median of 500"] = d["avg_len"]
# 2 penalty: 4 equal steps, total P = 2 (paper: 0.5 per step, 2 in total)
a = next(i for i, l in enumerate(L) if l.strip() == "tau = 0.3"); b = next(i for i, l in enumerate(L) if l.strip() == "step_penalties[k] = pen")
d = {"self": o, "np": np, "local_gains": [0.0] * 4, "step_penalties": [0.0] * 4, "total_penalty": 2.0}; exec(textwrap.dedent("\n".join(L[a:b + 1])), d)
out["penalty per step where the paper has 0.5"] = round(-float(d["step_penalties"][0]), 4); out["total where the paper has 2"] = round(-float(sum(d["step_penalties"])), 4)
f = next(n for n in ast.walk(ast.parse(S)) if isinstance(n, ast.FunctionDef) and n.name == "_assign_step_rewards"); f.decorator_list = []
d = {"torch": torch}; exec("from __future__ import annotations\n" + textwrap.dedent(ast.get_source_segment(S, f, padded=True)), d)
r = d["_assign_step_rewards"](o, torch.zeros(4), 4, [0, 1], [1.0, 0.0], [0.0, -0.1]); out["weights on gain and penalty"] = [round(float(r[0]), 4), round(float(r[1]) / -0.1, 4)]
# 3 and 4 advantage: 2 prompts x 2 correct answers, one step is worth exactly 0
C = open(repo + "/verl/trainer/ppo/core_algos.py").read(); f = next(n for n in ast.walk(ast.parse(C)) if isinstance(n, ast.FunctionDef) and n.name == "compute_grpo_outcome_plus_process_advantage")
d = {"torch": torch, "np": np}; exec("from __future__ import annotations\n" + "\n".join(C.splitlines()[f.lineno - 1:f.end_lineno]), d)
steps = [[(1, .3), (4, -.1)], [(1, 0.), (4, .2), (7, -.3)], [(1, 2.), (5, 1.)], [(2, 0.), (6, -1.)]]; ln = [7, 10, 8, 9]; gid = [0, 0, 1, 1]; T = 10
R = torch.zeros(4, T, dtype=torch.float64); M = torch.zeros(4, T, dtype=torch.float64)
for i in range(4):
    M[i, :ln[i]] = 1; R[i, ln[i] - 1] = 1
    for p, v in steps[i]: R[i, p] = v
got = d[f.name](R.clone(), M, np.array(gid), beta=0.0, theta=1.0)[0]
def paper(skip_zero, whole_batch):
    A = torch.zeros(4, T, dtype=torch.float64)
    for i in range(4):
        v = torch.tensor([x for j in range(4) if gid[j] == gid[i] for _, x in steps[j] if x or not skip_zero], dtype=torch.float64)
        for p, x in steps[i]:
            if x or not skip_zero: A[i, :min(p + 1, ln[i] - 1) + 1] += (x - v.mean()) / v.std()
    A = A * M; s = A.abs().sum() / M.sum() if whole_batch else (A.abs().sum(1) / M.sum(1))[:, None]
    return A / s
near = lambda x: bool((got - x).abs().max() < 1e-3)
out["code equals"] = {"paper formulas": near(paper(0, 0)), "zero steps left out only": near(paper(1, 0)), "one scale for the batch only": near(paper(0, 1)), "both": near(paper(1, 1))}
print(json.dumps(out))
