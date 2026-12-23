# VetScore: Risk-Weighted Fact Verification for Veterinary Long-Form QA with Citations

Paper: [arXiv:2608.03675](https://arxiv.org/abs/2608.03675) (v2) · Code and data: [PrimVet/VetScore](https://github.com/PrimVet/VetScore) at `4727f47` · Checked 23 Dec 2026

VetScore checks AI answers to vet questions. It splits an answer into claims, checks each claim against the sources the answer cites, and counts a mistake more when it could hurt an animal more.

## What I checked

Whether the released code does what the paper describes, and whether the dataset numbers in the paper come out of the released data.

## What I found

**1. Text with no citations gets a perfect score.** The paper says a segment with no references scores 0. The released code gives it 1.0. I ran their tool, unmodified, on a made-up answer with an invented drug dose and no sources. Its risk-weighted verification score came back as 1.0.

The same thing happens to 233 of the 1,200 public segments, because their source text had to be blanked for licensing. In a run of 40 random segments, 7 were blanked ones, and the share of "fully verified" segments was 26/40 (0.65). Without those 7 it's 19/33 (0.58).

**2. The agreement numbers match a bigger dataset than the paper describes.** Version 2 of the paper says 1,022 segments. Its two agreement values match all 1,200 in the release:

| Segments used | Segments | Claims | Verification α | Harm α |
|---|---|---|---|---|
| Paper v2 | 1,022 | 4,068 | 0.623 | 0.467 |
| Full release | 1,200 | 4,986 | 0.623 | 0.467 |
| Every excerpt has a valid citation label | 1,076 | 4,346 | 0.612 | 0.472 |

The differences are small. I can't tell whether the authors recalculated agreement on their 1,022.

**3. A possible gap I couldn't trigger.** If the AI judge rewords a claim, that claim's harm score goes missing and it can stop counting. That happened to 0 of 147 claims in my run.

**What matches:** the weight exponent (2.426), the 3.43 high-risk threshold, the annotator counts, and both agreement values on the full release. Two segments have two annotators instead of three. The paper scores only segments with valid citations, so I don't expect point 1 to change its tables.

## Run it yourself

You need Docker. There are no model calls.

```bash
git clone https://github.com/beartester34/paper-reproductions
cd paper-reproductions/vetscore-check
docker build -t vetscore-check . && docker run --rm vetscore-check
```

It downloads the authors' code at `4727f47`, checks the no-citation scores, the missing harm score, the dataset counts, the agreement values and the numbers under "What matches", and prints PASS or FAIL for each. The 40-segment judge run isn't part of it. Its scores are in [judge-run.json](judge-run.json).

## Run on InstaBox

I ran all of this on a free [InstaBox](https://instabox.sh) machine (4 vCPU, 8 GiB). To run the check on yours, sign in to their CLI and use the name of your machine:

```bash
python3 instabox_run.py MACHINE
```

| | |
|---|---|
| The check itself, including the download | 4 seconds |
| Everything, from waking the machine to pausing it | 51 seconds |
| The 40-segment judge run, CPU only | 32 minutes |
| What I paid | $0 (free plan) |

The log is in [instabox-run.txt](instabox-run.txt). The judge was MedGemma 1.5 4B, one of the judges in the paper, run through Ollama. I used the default `medgemma1.5:4b` (a 3.3 GB download) to fit the machine. The paper used the larger `medgemma1.5:4b-it-bf16`, so my judge scores aren't a rerun of theirs.

## What I didn't check

- The judge results (Tables 1, 2 and 10 to 14). The judges' outputs aren't in the release.
- Which 1,022 segments the paper used. No combination of the released citation labels gives that number.

## Reported

[Issue #1](https://github.com/PrimVet/VetScore/issues/1). No reply as of 23 Dec 2026.

Thanks to the authors for releasing the code and every annotator's scores.
