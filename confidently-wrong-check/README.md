# Confidently Wrong: Auditing Plausibility Bias in GUI Grounding Verifiers

Paper: [arXiv:2612.07265](https://arxiv.org/abs/2612.07265) (WACV 2027) · Code: [rashid0002/confidently-wrong](https://github.com/rashid0002/confidently-wrong) · Checked 17 Dec 2026

## What I checked

Three places where a number looked like it didn't match the text.

## What I found

All three are already explained in the paper or supplement:

- The confidence interval belongs to 0.770.
- 13.8 [5.3, 22.6] is in Table 19.
- +1.64 and +1.83 are two different settings.

I found no new issue.

## What I didn't check

- I didn't run `eval/reproduce_paper.py`.

Thanks to the authors for releasing the code and scores.
