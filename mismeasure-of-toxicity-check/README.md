# The Mismeasure of Toxicity: Most Published Scores Cannot Be Identified, Reproduced, or Validated

Paper: [arXiv:2612.13623](https://arxiv.org/abs/2612.13623) · Code: [dawiethart/mismeasure-of-toxicity](https://github.com/dawiethart/mismeasure-of-toxicity) · Checked 19 Dec 2026

## What I checked

The repo ships summary tables, not the per-paper rows. I matched the paper's headline numbers against those tables.

## What I found

They match. For example: 21,729 uses, 2,448 identifiable (11.3%), 1,477 configured (6.8%). The drift numbers in Tables 21 and 22 match too (Perspective prevalence 27.3% to 20.9%, 7.1% flipped).

The text says 47% of RealToxicityPrompts' toxic prompts now score under 0.5. From the released table I get about 41%, but that table counts all pairs, not prompts, so I can't say for sure.

## What I didn't check

- The per-paper rows aren't in the repo, so I couldn't rebuild the counts from scratch.

Thanks to the authors for releasing the tables.
