"""Recount of the PyTorch-to-HIP numbers in AgentKernelArena (arXiv 2605.16819).
The counts need only Python 3:   python3 check_agentkernelarena.py
To also check the evaluation script, give a full clone of AMD-AGI/AgentKernelArena:
                       python3 check_agentkernelarena.py PATH_TO_CLONE"""
import subprocess, sys

N = 24 * 3  # tasks x runs
# percentages printed in the paper: compiled and correct on the seen inputs (results table),
# passed and failed on the unseen inputs (figure labels)
PAPER = {
    "Cursor / GPT-5.4 High": (69.4, 69.4, 60, 40),
    "Cursor / Composer 2": (100.0, 100.0, 64, 36),
    "Cursor / GPT-5.3-Codex High": (93.1, 88.9, 75, 25),
    "Claude Code / Opus 4.6": (98.6, 97.2, 82, 18),
    "Cursor / Opus 4.7 High": (100.0, 100.0, 82, 18),
    "Claude Code / Sonnet 4.6": (100.0, 100.0, 86, 14),
    "Cursor / Opus 4.6 High": (100.0, 98.6, 89, 11),
    "Codex / GPT-5.3-Codex": (100.0, 100.0, 90, 10),
}


def count(percent, digits):
    """The only whole number out of N that rounds to this percentage."""
    fits = [k for k in range(N + 1) if round(100 * k / N, digits) == percent]
    assert len(fits) == 1, (percent, fits)
    return fits[0]


print(f"{'Agent':28} seen unseen failed  failed%  net  lost, of the kernels correct on seen inputs")
for agent, (comp, corr, ok, bad) in PAPER.items():
    seen, unseen, failed = count(corr, 1), count(ok, 0), count(bad, 0)
    assert unseen + failed == N
    low, high = max(0, seen - unseen), min(seen, failed)
    span = f"{low} of {seen} ({100 * low / seen:.1f}%)"
    if high != low:
        span += f" to {high} of {seen} ({100 * high / seen:.1f}%)"
    print(f"{agent:28} {seen:4} {unseen:6} {failed:6} {100 * failed / N:7.1f}% {seen - unseen:4}  {span}")

comp, corr = (count(p, 1) for p in PAPER["Cursor / GPT-5.4 High"][:2])
print(f"\nGPT-5.4 High on the seen inputs: {N - comp} of {N} did not compile, {N - corr} of {N} not correct")
print("59.7% as a share of the 50 kernels correct on the seen inputs:",
      [k for k in range(51) if round(100 * k / 50, 1) == 59.7] or "no whole number fits")
print("59.7% as a share of all 72:", [k for k in range(N + 1) if round(100 * k / N, 1) == 59.7])
print("Score of a correct 2x kernel with the paper's formula:", 20 + 100 + 100 * 2)

if len(sys.argv) > 1:
    for commit in ("e3666901", "7ab6bdd3"):
        text = subprocess.run(["git", "-C", sys.argv[1], "show", commit + ":held_out/run_heldout_eval.py"],
                              capture_output=True, text=True, check=True).stdout
        lines = [(i, l.strip()) for i, l in enumerate(text.splitlines(), 1) if "original_run_pass_correctness" in l]
        print(f"\n{commit}: original_run_pass_correctness appears on {len(lines)} line")
        for i, l in lines:
            print(f"  line {i}: {l}")
