# Confident, Not Calibrated: Auditing System-One Decision Models and LLMs for Automated Triage

Paper: [arXiv:2612.00235](https://arxiv.org/abs/2612.00235) · Code: [nikhileshnarkhede/trustgate](https://github.com/nikhileshnarkhede/trustgate) · Checked 19 Dec 2026

## What I checked

The repo has the result tables but not the raw model outputs. I compared the paper's numbers with the CSVs in `results/`.

## What I found

They match. The over- and under-confidence counts (CLINC150 under-confident on 15 of 16 runs, MASSIVE over-confident on 11 of 11, Qwen3-8B on 9 of 9), the median ECE drop on the 35 Laya rows from 0.164 to 0.053, and Tables 2 and 3 all line up, apart from rounding.

## What I didn't check

- Some per-class numbers are in a Zenodo zip I didn't download.
- I didn't re-run the models.

Thanks to the authors for releasing the tables and metric code.
