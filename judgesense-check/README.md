# JudgeSense: A Benchmark for Prompt Sensitivity in LLM-as-a-Judge Systems

Paper: [arXiv:2604.23478](https://arxiv.org/abs/2604.23478) · Code: [rohithreddybc/judgeSense](https://github.com/rohithreddybc/judgeSense) · Checked 15 Dec 2026

## What I checked

The relevance score (ΔJSS) in the release only used rows where the right answer sat at position A. I reported that, then re-ran the relevance items with thinking on for Qwen3 8B and Qwen3 14B.

## What I found

The author re-scored my reruns and got the same gaps I did: −0.002 for the 8B and +0.002 for the 14B. In these reruns the gap was near zero.

One correction: the 8B preference number I reported (+0.050) compared orders, not answer positions. Split the right way, the author got −0.019, and the interval crosses zero.

## What I didn't check

- I changed thinking and the system prompt in the same rerun, so I can't say which change made the difference.
- I didn't recompute the author's preference split.

## Reported

[Issue #2](https://github.com/rohithreddybc/judgeSense/issues/2). The author put my rerun in ERRATA §9 (commit `e710a7e`) with my name. Items 9–11 of the errata came from my review, and he said he'll add me to the acknowledgements in the next version.

Thanks to the author for the open code and for taking the check seriously.
