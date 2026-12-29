# DPrivBench check

Paper: DPrivBench: Benchmarking LLMs' Reasoning for Differential Privacy (arXiv 2604.15851v5)
Authors' repo: https://github.com/erchiw/DPriv-Bench (commit `4ad0d6a`)

**Result: all 176 numbers that I could recount match the released files.**

| Part of the paper | Printed values that match |
|---|---|
| Category 1 accuracy, 6 closed models (with ±) | 78 of 78 |
| Category 2 F1, precision and recall, 6 closed models (with ±) | 36 of 36 |
| Topic table, 18 topics and 2 models | 36 of 36 |
| Reasoning quality, 4 models (with ±) | 24 of 24 |
| One-shot accuracy, 2 models | 2 of 2 |
| **Total** | **176 of 176** |

For Category 1 and Category 2, I also read the yes or no from the 21,390 model answers that were scored and compared each one with your saved score. None disagree. In 3 answers the final yes or no was not clear to my script, so I used your score there. The Category 1 answer files have 102 answers and the score files have 98, so I left out the same four answers (positions 46, 47, 84 and 85, counted from 0) in all 180 files. With that, everything lines up.

## Four small notes

None of them changes an average score in the tables.

**1. One-shot table, the ± values.** The caption says 1.96 × standard error, but the printed values are 1.96 × standard deviation. Your notebook already says this in a comment. With 1.96 × standard error, 0.065 becomes 0.029 and 0.073 becomes 0.032.

**2. One-shot files for Gemini 2.5 Flash.** For seeds 231 and 764, 10 saved answers do not agree with the prediction file: 5 say "yes" where it has "no" (for example seed 231, question 64), and 5 say "no" where it has "yes" (for example seed 231, question 74). The answers to the last questions are missing, 29 in total. If I use the saved answers where they exist, and your predictions for the missing ones, the average accuracy is still 0.661. Are these answer files from another run?

**3. Two sentences in the results section.** The text gives GPT-5-High "perfect accuracy" on Report-Noisy-Max with Laplace noise, but the table has 0.998 (489 of 490). GPT-5-High and Gemini-3-Pro-High are called the two best-performing models, but the Category 2 table has three models above both of them.

**4. Category 1 table caption.** Model-Avg and Task-Avg are swapped. The caption says that Model-Avg is the average over the six tasks for each model, but that column is headed Task-Avg.

## What I did not check

I could not check GPT-5.5, GPT-5.4, Gemini-3.1-Pro and the open-weight models, because their answers are not in the repo. I did not check the theorem and retrieval figure, whether the yes and no labels are mathematically right, or whether the judge model rated the reasoning correctly.

## Run it

```
git clone https://github.com/erchiw/DPriv-Bench
python3 check_dpriv.py DPriv-Bench
```

It needs only Python 3. My output is in `output.txt`. I did not run the models again.

If you think there is a mistake in our work, kindly let us know by opening an issue in this repo. We will check it again and correct it.

Sunny Raghvendra Singh (@beartester34). Found using AI tools in my own detection-and-fix workflow; all checks above were run in my own sandbox.
