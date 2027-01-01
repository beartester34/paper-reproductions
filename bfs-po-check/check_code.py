"""python3 check_code.py PATH_TO_BFS-PO   Runs two pieces of the authors' code on small inputs. Needs torch, and what their verifier.py imports."""
import importlib.util, sys
import torch
R = sys.argv[1].rstrip("/") + "/trl/rewards/"
def load(name, f): sp = importlib.util.spec_from_file_location(name, R + f); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m

def main():
    V = load("verifier_file", "verifier.py")
    print("1. Percent sign. 10% is read as", V.parse_digits("10%"))
    for p, g in (("10%", "10"), ("10", "10")): print(f"   answer {p}, key {g}: {V.math_equal(p, g)}   with include_percentage=True: {V.math_equal(p, g, include_percentage=True)}")

    B = load("branch_file", "branch_advantages.py")
    # Two first answers (0 and 1). Answer 0 is split at token 2 (new answers 2, 3) and later at token 5 (new answers 4, 5).
    r = [1., 0., 0., 0., 1., 1.]; t = torch.tensor(r)
    adv = B.compute_branch_advantages(rewards=t, expansions=[[[0, 2], [0, 5]]], completion_ids_list=[[1] * 8] * 6, advantages_shape=8, bfs_po_k=2, num_generations=6, accuracies=r)
    code = (adv[0, 0] * (t.std() + 1e-4) + t.mean()).item()          # undo the normalization to get the reward of the first tokens of answer 0
    later = (r[0] + r[4] + r[5]) / 3                                  # node at token 5: its own continuation and answers 4, 5
    paper = (later + r[2] + r[3]) / 3                                 # node at token 2: the average of its three children
    print(f"2. Reward of the shared first tokens. Code: {code:.2f}   Average of the children, as in the paper: {paper:.2f}   Average of all answers below: {(r[0] + r[2] + r[3] + r[4] + r[5]) / 5:.2f}")
if __name__ == "__main__": main()
