# Rubric-as-a-Variable: A Large-Scale Controlled Study of Rubric Design Properties and LLM-Judge Reliability

Paper: [arXiv:2612.22475](https://arxiv.org/abs/2612.22475) · Code: [Chao1208/rubric-as-a-variable](https://github.com/Chao1208/rubric-as-a-variable) at `0f01017` · Checked 19 Dec 2026

## What I checked

I read the paper and the analysis code and followed three leads: how items with missing judge ratings are weighted, a wide M3 interval, and two different item counts (8,752 and 8,762).

## What I found

All three are already explained in the code or the paper. The item counts are the same data split, stated in the appendix.

On 18 Dec the author corrected the ranking figures himself (Kendall τ-b 0.79 became 0.93).

I found no new issue.

## What I didn't check

- I didn't re-run the reproduce script or call the judges.

Thanks to the authors for releasing the code and labels.
