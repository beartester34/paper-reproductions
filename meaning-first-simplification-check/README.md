# Validate, Diagnose, Distill: Meaning-First Evaluation of LLM Text Simplification for Accessible Psychosocial Counselling

Paper: [arXiv:2612.23275](https://arxiv.org/abs/2612.23275) · Code: [th-nuernberg/meaning-first-simplification](https://github.com/th-nuernberg/meaning-first-simplification) at `4f755c0` · Checked 17 Dec 2026

## What I checked

I recomputed the human-validation numbers from the released ratings CSV and score files. No model calls.

## What I found

The numbers match:

| | Paper | Mine |
|---|---|---|
| Krippendorff's α | 0.51 | 0.513 |
| Judge pairwise ρ | +0.529 | +0.529 |
| Lost or weakened messages | 93 vs 47 | 93 vs 47 |
| Wilcoxon | W = 121.5, 43:5 | W = 121.5, 43:5 |

Two scripts (05 and 16) need `scenario-177-results.json`, which isn't in the release, so they can't run as shipped. Script 05 also needs `easylanguage-ai/texte_complexity_top100.json`, which isn't there either. Script 16's human ratings are already in the released CSV.

## What I didn't check

- I didn't run scripts 05 and 16, or call the judge again.
- I checked the human-validation numbers above, not every table.

## Reported

[Issue #1](https://github.com/th-nuernberg/meaning-first-simplification/issues/1): point script 16 at the CSV and note what script 05 still needs. No reply as of 19 Dec 2026.

Thanks to the authors for releasing the code and ratings.
