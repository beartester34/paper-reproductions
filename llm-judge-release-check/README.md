# Behind Aggregate Scores: What Systematically Varying Arena-Hard's LLM Judge Reveals

Paper: [arXiv:2610.30512](https://arxiv.org/abs/2610.30512) · Code: [yorkel/llm-judge-release](https://github.com/yorkel/llm-judge-release) at `f68b5d7` · Checked 19 Dec 2026

## What I checked

I read the scoring code, the main estimators and the shipped tables. I didn't re-run them.

## What I found

The code covers Tables 1–3 and Figures 1–3, and the things that first looked like bugs are explained in the methods.

One notebook (`10c_axis_fingerprints.ipynb`) puts incomplete comparisons in the wrong group. That could change some p-values in the style tests. It was already flagged in a public review (CounterResearch, 4 Nov 2026), so it's not a new find.

## What I didn't check

- I didn't re-run the code, so I can't say the printed numbers come back exactly.

Thanks to the authors for releasing the tables and code.
