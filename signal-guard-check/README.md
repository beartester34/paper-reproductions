# Multiplicity Amnesia and Paralysis in LLM Data Agents

Paper: [arXiv:2612.15333](https://arxiv.org/abs/2612.15333) · Code: [eldridzakis/signal-guard](https://github.com/eldridzakis/signal-guard) · Checked 16 Dec 2026

## What I checked

The paper says holdout findings are tested with a CMH test. The code uses a different test. I rescored the saved sessions with CMH, then again with a continuity correction. No model calls.

## What I found

With CMH, none of the 762 live findings change verdict. It does change 146 replay results, which moves Table 2's false-discovery rates by under 1 percentage point. The main safety and recall results stay as reported.

With a continuity correction added, 4 live findings flip from pass to fail, and Study 1's SignalGuard false-discovery rate goes from 3.9% to 5.2%.

## What I didn't check

- 656 local-model sessions only have summary files, so I couldn't rescore them one by one.

Thanks to the authors for releasing the code and session logs.
