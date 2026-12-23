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

## Run it yourself

You need git and Python 3.12 with venv (on Debian and Ubuntu, that's the `python3.12-venv` package). It doesn't call any models.

```bash
git clone https://github.com/beartester34/paper-reproductions
cd paper-reproductions/ability-levels-audit
bash run.sh
```

It downloads the authors' release at `6f966d0`, installs the numpy and scipy versions they pinned, runs their three scripts and compares the results with the paper. You get PASS or FAIL for each number.

It covers the main results, the sign rule and the authors' saved files. The hash, timestamp and call-count checks listed above were separate, and `run.sh` doesn't repeat them.

To run it on an [InstaBox](https://instabox.sh) machine, sign in to their CLI and use the name of your machine. It needs Docker, which their default `agent-browser` template has:

```bash
python3 instabox_run.py MACHINE
```

This goes through InstaBox's MCP server. It wakes the machine if it's paused, copies the files, builds a clean container and runs the check. If the machine was paused, it gets paused again. If it was already running, it's left running. The base Docker image is pinned by its hash.

The log of the run timed below is in [instabox-run.txt](instabox-run.txt).

Watch a later run: [2-minute video](https://beartester34.github.io/instabox-paper-checks.mp4). It covers both papers, and this one took 65 seconds.

### What a run costs

Timed on 23 Dec 2026 on a free InstaBox machine (4 vCPU, 8 GiB). The base Docker image was already on the machine. My first run, which had to download it, took 56 seconds in total:

| | |
|---|---|
| The check itself, including downloads | 14 seconds |
| Everything, from waking the machine to pausing it | 51 seconds |
| What I paid | $0 (free plan) |
| Same run at InstaBox's paid rates | under $0.001 for CPU and memory |
| Model API calls | $0 |

The paid figure uses $0.004 per vCPU-hour and $0.00225 per GiB-hour. It leaves out storage and data transfer.

## Run the authors' scripts by hand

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
