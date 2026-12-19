# Answer-Only Accuracy Measures the Wrong Construct: An Anti-Guessing Verification-Gap Protocol for Trustworthy Olympiad-Math Evaluation

Paper: [arXiv:2612.02543](https://arxiv.org/abs/2612.02543) · Code: [santiagorq2405/numina-hard-guess-benchmark](https://github.com/santiagorq2405/numina-hard-guess-benchmark) at `4bd0a84` · Checked 19 Dec 2026

## What I checked

`reproduce_headline.py` gives the headline numbers exactly. Then I looked at the bad-data filter. It removes problems with answers like `proof` or `notfound`, but only in Stage A.

## What I found

98 Stage B problems still have a placeholder answer (`notfound`, `not found`, `proof`, or blank), and some model answers were marked correct against them. With those 98 removed:

| | Released | Without the 98 |
|---|---|---|
| Relative gap | 21.35% | 19.82% |
| Stage A vs Stage B difference | 0.21 pp | 1.83 pp |

The headline still sits inside the paper's interval and below the AIME control, so the main result holds. The part that moves is how well the two stages agree.

## What I didn't check

- I didn't call the models again or fix the answers from the solution text.

## Reported

[Issue #1](https://github.com/santiagorq2405/numina-hard-guess-benchmark/issues/1), with the script and the 98 ids in [this gist](https://gist.github.com/beartester34/6bb4b0292dd37726d0633d60b8f9c0ee). No reply as of 19 Dec 2026.

Thanks to the authors for releasing the data and the reproduction script.
