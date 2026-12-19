# DEBISS-eval: Expert-Annotated Assessment of Brazilian Portuguese Debate Data for LLM Evaluation

Paper: [arXiv:2612.01856](https://arxiv.org/abs/2612.01856) · Code: [AINDA-Project-UFCG/DEBISS-Eval](https://github.com/AINDA-Project-UFCG/DEBISS-Eval) at `ca9d78e` · Checked 19 Dec 2026

## What I checked

I ran the released analysis scripts on the released outputs. No model calls.

## What I found

Tables 10, 11 and 14, the τ column of Table 7, and the expert ICC all match.

Table 7's "% Id." says it's the share of debates where all three runs gave the same ranking. The script actually counts agreement between pairs of runs. Counted the way the caption says:

| | Paper | All three runs agree |
|---|---|---|
| Overall | 61% | 47% |
| Claude | 64% | 50% |
| Gemini | 65% | 50% |
| GPT-4o | 55% | 42% |

Tables 12 and 13 don't come out of the released script and data. The paper and repo use different debate counts, ranking methods and tie rules for this part, so I couldn't tell which setup made the paper's numbers.

## What I didn't check

- I didn't try other setups to make Tables 12–13 match.

## Reported

[Issue #1](https://github.com/AINDA-Project-UFCG/DEBISS-Eval/issues/1), with the script and outputs in [this gist](https://gist.github.com/beartester34/489aec75f6657d95f0a075390c1c2ebc). No reply as of 19 Dec 2026.

Thanks to the authors for releasing the outputs and scripts.
