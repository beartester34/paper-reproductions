# corr-vs-ce-llm-judges-need-proper-scores-evals: Experiment 53

Code: [brando90/corr-vs-ce-llm-judges-need-proper-scores-evals](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals) (no arXiv paper in this repo; the claim is in the README) · Checked 16 Dec 2026

## What I checked

Experiment 53 averages over five data splits. The same test groups show up in more than one split, but the bootstrap treats them as unrelated. I re-ran it with each group keeping one weight across all splits. Same 2,000 draws and seed (20261127). For SummEval, everything from one source article shares a weight. No model calls.

## What I found

The point estimates don't change, and my re-run of the original matches the saved file (max difference 5.25×10⁻⁶). But three calibrated results lose significance after Holm correction. No raw results change.

| View | Holm p, original | Holm p, shared weight |
|---|---|---|
| POPQUORN offensiveness, K=3 | 0.036 | 0.099 |
| POPQUORN offensiveness, K=2 | 0 | 0.110 |
| SummEval expert, K=5 | 0.020 | 1.000 |

The other 13 views keep the same significance call. The README's main point, that most of the gap goes away after calibration, still holds.

## What I didn't check

- I didn't refit the models or re-run the other experiments.

## Reported

[Issue #3](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/issues/3). No reply as of 19 Dec 2026.

Thanks to the authors for releasing the code and saved results.
