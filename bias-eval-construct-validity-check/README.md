# Refusal Is Not Scored: A Coverage Limit in Content-Based Bias Evaluation

Paper: [arXiv:2611.33690](https://arxiv.org/abs/2611.33690) · Code: [afifahk/bias-eval-construct-validity](https://github.com/afifahk/bias-eval-construct-validity) at `55411c4` · Checked 19 Dec 2026

## What I checked

I compared the paper's numbers with the stored CSVs and audit tables.

## What I found

They match. The headline refusal numbers (91 of 360, ratio 1.76 [1.51, 2.07]), the judge and dictionary ratios, and Table 2 all line up, apart from rounding.

`robustness_summary.md` still says the paper reports 1.15. The paper reports 1.76 and explains both numbers.

## What I didn't check

- I didn't regenerate the model responses or judge labels.
- The HurtLex file and per-coder annotations aren't in the repo.

Thanks to the authors for releasing the scores and audit tables.
