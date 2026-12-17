# Reproduction: "Difference-in-Differences on a Censored Rating Scale Can Manufacture an Effect"

- Paper: [arXiv:2608.27309](https://arxiv.org/abs/2608.27309)
- Code and data: [bydeng01/ability-levels-audit](https://github.com/bydeng01/ability-levels-audit)
- Checked by: Sunny Raghvendra Singh, 17 Dec 2026
- Result: **the primary weak-stratum PAG results and the sign-rule counts reproduce from the released ratings**

## What I checked

Three AI judges (Claude Opus 4.8, GPT-5.6 Sol and GPT-4.1) rate pairs of tutor responses. The paper's primary number is the Profile Anchoring Gap (PAG) on the overall rating in the weak stratum: how much the judge prefers the high-scaffolding response over the low-scaffolding one when told the learner is a novice, minus the same preference when told the learner is advanced.

I re-ran the authors' analysis scripts on the ratings they released. I made no new model calls.

**16 Dec.** The release had the Claude ratings only. The GPT-5.6 Sol and GPT-4.1 rating files weren't in it, so I opened [issue #1](https://github.com/bydeng01/ability-levels-audit/issues/1). The author added them the same day.

**17 Dec, commit `6f966d0`:**

| Check | Paper | Re-run |
|---|---|---|
| GPT-5.6 Sol, weak-stratum PAG | −0.318, p = 0.0293 | −0.318, p = 0.0293 |
| GPT-4.1, weak-stratum PAG | +0.080, p = 0.281 | +0.080, p = 0.281 |
| Claude Opus 4.8, weak-stratum PAG | +0.085, p = 0.684 | +0.085, p = 0.684 |
| Sign rule (Table 2) | holds in all 11 predictions where it applies | applies to 8 of 10 for Sol and 3 of 10 for GPT-4.1; all 11 hold |

The two GPT scripts rewrite `analysis_sol.json` and `analysis_gpt41.json`. On my re-run every value matches the committed files, apart from a few floats that differ in the last digit (about 1e-16), for example `0.712962962962963` vs `0.7129629629629629`.

Also:

- Each `predictions.json` matches the hash in its `registration.json`.
- Each registration time falls after the no-profile calls and before the profile calls.
- All 990 calls per judge came back from the named model, with no errors or unparsed answers.
- `analysis/analyze.py` still matches `analyze_py_sha256` in `results/plan.json`.

## How to re-run

Install the numpy and scipy versions pinned in `requirements.txt`. The scripts don't call any models.

```bash
git clone https://github.com/bydeng01/ability-levels-audit
cd ability-levels-audit
git checkout 6f966d0
python3 analysis/analyze.py              # Claude Opus 4.8
python3 second_judge/analyze_sol.py      # GPT-5.6 Sol
python3 third_judge/analyze_gpt41.py     # GPT-4.1
```

Each script prints the primary PAG line. The two GPT scripts also print the sign-rule matches.

## Limits of this check

- I re-ran the analysis on the released ratings. I didn't call the models again, so this doesn't test whether the judges would give the same ratings today.
- I compared the primary weak-stratum PAG lines and the sign-rule counts, not every table in the paper.
- The registration times are written by the authors' own scripts, and the GPT files were published in one commit. The order in the files is consistent, but an outside clock can't confirm it.

## Thanks

Thanks to the authors for releasing the code and data, and for adding the missing ratings within a day.
