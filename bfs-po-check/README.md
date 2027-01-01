# BFS-PO check

Paper: BFS-PO: Best-First Search for Large Reasoning Models (arXiv 2602.14917)
Authors' repo: https://github.com/aimagelab/BFS-PO (commit `d9988e1`)

This goes with an issue in the authors' repo. "You" and "your" mean the authors.

In the paper's Qwen3-1.7B table, the Zero-shot row is taken from the Extra-CoT paper, as the authors say. I ran the base model and the released adapter side by side with the authors' prompts and scorer, to see if the gain stays the same.

**Your result holds.** BFS-PO is 10.5 points more accurate than the base model in my run (95% interval 8.6 to 12.6), and its reasoning is 40.0% shorter (34.4 to 44.7). Your paper says 10.6 points and 40.1%.

## The rerun

Paper's numbers in brackets. "Unfinished" means the model did not close its thinking within 4,096 tokens. Each test has the same weight in the last row.

| Test | Base: correct | Base: tokens | Base: unfinished | BFS-PO: correct | BFS-PO: tokens | BFS-PO: unfinished |
|---|---|---|---|---|---|---|
| GSM8K | 87.3% (86.8) | 885 (873) | 4.1% | 88.5% (89.7) | 437 (437) | 0.0% |
| MATH-500 | 64.9% (64.2) | 1,637 (1,675) | 28.2% | 80.5% (81.6) | 976 (968) | 1.2% |
| AMC2023 | 38.4% (47.5) | 2,068 (2,092) | 55.5% | 60.6% (64.7) | 1,558 (1,558) | 4.2% |
| MMLU-STEM | 76.1% (74.1) | 1,136 (1,081) | 9.0% | 79.3% (79.3) | 465 (459) | 0.0% |
| Average | 66.7% (68.2) | 1,431 (1,430) | 24.2% | 77.2% (78.8) | 859 (856) | 1.4% |

The average is close to the row from Extra-CoT. AMC2023 is the one test where the base model is clearly lower in my run. It has only 40 questions.

## A suggestion: report the unfinished answers

An answer that does not close its thinking gets a score of 0. In my run, pairs of answers where at least one of the two models did not finish give about 9.6 of the 10.5 points. Pairs where both finished give about 1 point.

This does not make the gain smaller. At 4,096 tokens, BFS-PO finishes its thinking much more often, and that is part of what you measure. But I did not find these numbers in the paper, and they would help readers see where the gain comes from at this limit. I did not test a higher limit, so I cannot say what happens there.

The same answers also matter for the average length. Your code leaves them out (`grpo_trainer.py` line 1380, and the comment in `eval_bfs_po_lora_16_seeds.sh`), but the Metrics section does not say it. The rule does not favor BFS-PO here: with unfinished answers counted as 4,096 tokens, the reasoning is 54.9% shorter in my run, not 40.0%.

## Two notes on the code

1. **The scorer marks `10%` wrong when the key is `10`.** `parse_digits` in `verifier.py` reads `10%` as 0.1, and `include_percentage` is never turned on. In my GSM8K run, 14 right answers of the base model are marked wrong for this, and none of BFS-PO. If I count them as right, the gain on GSM8K goes from 1.1 to 0.1 points (1.1 is before rounding, the table gives 1.2), and the average gain from 10.5 to 10.3. So it does not change the main result. I cannot say if it changes your GSM8K row, because I do not have the answers behind the Extra-CoT number. The accuracy part of your training reward uses the same scorer.
2. **The reward inside the tree is averaged in a different way than in the paper.** In the paper, the reward of an inner node is the average of its children, step by step. `subtree_stats` in `branch_advantages.py` takes the average of all answers below the node, each counted once. The two can differ when a branch is split again. In a small made-up example with 6 answers and two splits, the paper's formula gives 0.33 and the code gives 0.60. Your training script uses more answers and three backtracking rounds, and I do not know how much this changes the training. Could you tell me which of the two you intended?

## What is different in my run, and what I did not check

- Rounds: 1 for GSM8K, 4 for MATH-500, 16 for AMC2023 and 1 for MMLU-STEM. You used 16 seeds for BFS-PO on every test.
- I used vLLM 0.10.0 with the V0 engine, in half precision (fp16), on two T4 cards, which do not support bf16. Temperature 0.7, top-p 0.9 and the 4,096 limit are the same as yours.
- The intervals only cover the choice of questions.
- I did not rerun DAPO, TreeRL, the other tables or the training.

## Files

- `base.csv`, `bfs-po.csv`: every answer, with test, question, round, correct or not (your scorer), thinking tokens, finished thinking or not, all tokens, and the percent sign cases. The answer texts and the scripts that generated them are not here.
- `check_bfs.py`: makes the table, the intervals and the other numbers of the rerun from these two files. Needs only Python 3.
- `check_code.py`: runs the percent sign and the tree example on your code. Needs torch and the packages of your `verifier.py`: `python3 check_code.py PATH_TO_BFS-PO`.
- `output.txt`: the output of both.

If you think there is a mistake in our work, kindly let us know here. We will check it again and correct it.

If you use any of these notes, please credit Sunny Raghvendra Singh (@beartester34).
