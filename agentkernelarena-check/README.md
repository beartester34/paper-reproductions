# AgentKernelArena check

Paper: AgentKernelArena: Generalization-Aware Benchmarking of GPU Kernel Optimization Agents (arXiv 2605.16819)
Authors' repo: https://github.com/AMD-AGI/AgentKernelArena (commit `43d3ef5`)
Issue: https://github.com/AMD-AGI/AgentKernelArena/issues/203 (open, no reply yet)

The paper's conclusion says that agents writing GPU kernels from scratch (PyTorch-to-HIP) "suffer correctness drops of up to 40% on unseen input configurations". I checked what this 40% is counted from.

**It is counted from all 72 submitted kernels, including any that had already failed on the inputs the agent saw.** The 40% is GPT-5.4 High: 29 of 72 kernels fail on the unseen inputs. On the seen inputs, 22 of its 72 kernels had already failed. How many kernels are in both groups is not in the released files, so this is an open question to the authors, not a proven error.

## The counts

Each agent has 24 tasks and 3 runs, so 72 kernels. I turned the percentages in the paper's table and figure back into counts:

| Agent | Correct on seen inputs | Correct on unseen inputs | Unseen failures, out of 72 | Net loss, seen to unseen |
|---|---|---|---|---|
| Cursor / GPT-5.4 High | 50 (69.4%) | 43 (59.7%) | 29 (40.3%) | 7 |
| Cursor / Composer 2 | 72 (100%) | 46 (63.9%) | 26 (36.1%) | 26 |
| Cursor / GPT-5.3-Codex High | 64 (88.9%) | 54 (75%) | 18 (25%) | 10 |
| Claude Code / Opus 4.6 | 70 (97.2%) | 59 (81.9%) | 13 (18.1%) | 11 |
| Cursor / Opus 4.7 High | 72 (100%) | 59 (81.9%) | 13 (18.1%) | 13 |
| Claude Code / Sonnet 4.6 | 72 (100%) | 62 (86.1%) | 10 (13.9%) | 10 |
| Cursor / Opus 4.6 High | 71 (98.6%) | 64 (88.9%) | 8 (11.1%) | 7 |
| Codex / GPT-5.3-Codex | 72 (100%) | 65 (90.3%) | 7 (9.7%) | 7 |

## Why the two groups may overlap

All 22 early failures of GPT-5.4 High are kernels that did not compile. The appendix says the most common cause is a missing or malformed entry point. If nobody changed that, it would likely fail again on the unseen inputs.

- If all 22 failed again, GPT-5.4 High lost 7 of the 50 kernels that worked, which is 14%. Composer 2 would then be the agent that loses the most, with 26 of 72 (36.1%).
- If none of them did, it lost 29 of 50, which is 58%.

The two versions of the evaluation script from around the time of the paper (`e3666901` and `7ab6bdd3`) save whether a kernel was correct on the seen inputs, but do not use it in the counts. The authors can answer this from their saved results.

## What holds

- Agents do lose correctness on unseen inputs. Composer 2 had no failures on the seen inputs, and 26 of its 72 kernels failed on the unseen ones.
- The metric is correct as the paper defines it. My question is only about calling it a drop on unseen inputs.
- The current script in the repo requires an accepted candidate, so new runs are not affected in the same way.

One small thing: the Scoring paragraph says a 2× kernel scores 420. The formula above it gives 320.

## What I did not check

I did not run any kernels. I assume that the table and the figure come from the same runs.

## Files

- `check_agentkernelarena.py`: makes the counts above from the percentages in the paper. The counts need only Python 3; reproducing `output.txt` also needs Git and a full clone of the authors' repo. With the path to that clone, it also shows where the script saves the result on the seen inputs.
- `output.txt`: its output.

If you think there is a mistake in our work, kindly let us know here. We will check it again and correct it.

If you use any of these notes, please credit Sunny Raghvendra Singh (@beartester34).
