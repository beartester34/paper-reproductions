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

## Run it yourself

You need git and Python 3. There's nothing to install and no model calls.

```bash
git clone https://github.com/beartester34/paper-reproductions
cd paper-reproductions/numina-hard-guess-check
bash run.sh
```

It downloads the authors' code at `4bd0a84`, runs their script, then runs mine. My script works out the numbers in this note again and prints PASS or FAIL for each one.

To run it on an [InstaBox](https://instabox.sh) machine, sign in to their CLI and use the name of your machine. It needs Docker, which their default `agent-browser` template has:

```bash
python3 instabox_run.py MACHINE
```

This goes through InstaBox's MCP server. It wakes the machine if it's paused, copies the files, builds a clean container and runs the check. If the machine was paused, it gets paused again. If it was already running, it's left running. The base Docker image is pinned by its hash.

The log of the run timed below is in [instabox-run.txt](instabox-run.txt).

Watch a later run: [2-minute video](https://beartester34.github.io/instabox-paper-checks.mp4). It covers both papers, and this one took 41 seconds.

### What a run costs

Timed on 23 Dec 2026 on a free InstaBox machine (4 vCPU, 8 GiB):

| | |
|---|---|
| The check itself, including the download | 4 seconds |
| Everything, from waking the machine to pausing it | 40 seconds |
| What I paid | $0 (free plan) |
| Same run at InstaBox's paid rates | under $0.001 for CPU and memory |
| Model API calls | $0 |

The paid figure uses $0.004 per vCPU-hour and $0.00225 per GiB-hour. It leaves out storage and data transfer. The base Docker image was already on the machine, so a first run takes a bit longer.

## What I didn't check

- I didn't call the models again or fix the answers from the solution text.

## Reported

[Issue #1](https://github.com/santiagorq2405/numina-hard-guess-benchmark/issues/1), with the script and the 98 ids in [this gist](https://gist.github.com/beartester34/6bb4b0292dd37726d0633d60b8f9c0ee). No reply as of 19 Dec 2026.

Thanks to the authors for releasing the data and the reproduction script.
