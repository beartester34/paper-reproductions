# SwAP check

Paper: Stepwise Penalization for Length-Efficient Chain-of-Thought Reasoning (arXiv 2603.00296)
Authors' repo: https://github.com/Kaylee0501/SwAP (commit `2c39da5`)

This goes with an issue in the authors' repo. "You" and "your" mean the authors.

**The shorter answers hold.** SwAP's answers are 71.7% shorter in my run (95% interval 69.3 to 73.9). The same average from the four math rows of your table is 63.1%. SwAP's own lengths are close to yours. My number is larger because the original model wrote longer answers in my run, and that is my main question below.

## The rerun

Paper's numbers in brackets:

| Test | Original: correct | Original: tokens | SwAP: correct | SwAP: tokens |
|---|---|---|---|---|
| MATH-500 | 85.5% (83.4) | 5,458 (4,777) | 86.9% (86.5) | 1,430 (1,597) |
| AMC23 | 72.2% (70.0) | 9,833 (7,722) | 74.2% (78.3) | 2,593 (2,645) |
| AIME24 | 28.8% (26.7) | 17,038 (12,571) | 33.8% (34.0) | 5,039 (4,915) |
| AIME25 | 24.2% (23.3) | 15,720 (12,247) | 22.1% (23.3) | 4,545 (4,627) |

Averaged over the four tests, SwAP is 1.6 points more accurate in my run (95% interval -1.0 to 4.1). The same average from your table is 4.7 points. My interval includes no gain and a loss of about 1 point, so my run is too small to confirm a gain. It also does not show that your table is wrong, because my setup is different from yours (see the end).

## Question: which settings produced the table?

The original model's answers are 14% to 36% longer in my run than in the paper, on all four tests. SwAP's are within 3% on three tests, and 10% shorter on MATH-500.

The paper gives a maximum of 32,768 tokens, `swap/evaluate.py` has it as the default, and I used it too. As a test, I capped the saved token counts at 16,384 and counted every longer answer as wrong, without generating again. The original model's lengths then become 4,742, 7,998, 12,371 and 12,083, which is within 4% of your table on every test, and the gain becomes 3.1 points (95% interval 0.6 to 5.6). 16,384 is also the `model_max_length` in the tokenizer config of both models, but that does not tell which limit you used.

I only noticed this after I had the results, so it is a clue and not a finding. My half precision or the older vLLM engine (V0) could also make the original model write longer. Could you confirm that the table was made with the 32,768 limit, and tell me the vLLM version, the engine (V0 or V1) and the precision (dtype)?

## Four places where the released training code does more than the paper describes

I ran these lines of your code on small made-up inputs and compared them with the formulas in Section 3. I do not know how much each one changes the result. Adding them to the paper would help people who build SwAP from the text.

1. **The target length has a floor.** When a group has correct answers, the paper uses their median length. The code uses at least 1,024 tokens (`max_token_len`, `step_pos_reward.py` line 556). A median of 500 becomes 1,024.
2. **The penalty of a step is capped and scaled.** In the paper, step k gets the full `-P * w_k`. The code caps it at 0.15 per step (lines 643 and 644) and does not move the rest to other steps. Then it multiplies the gain by 0.5 and the penalty by 0.3 (line 418). The values are in `swap_1_5b.yaml`.
3. **Steps with a reward of exactly 0 are left out.** `core_algos.py` finds the steps with `token_level_rewards != 0`. So a step with no gain and no penalty is not in the mean and standard deviation, and gets no normalized reward.
4. **The process signal has one scale for all correct answers in the batch.** The paper divides by the average absolute value over each trajectory. The code computes one scale from the tokens of all correct answers in the batch, and keeps it inside fixed limits (`core_algos.py` lines 472 to 475).

## What is different in my run, and what I did not check

- I used 2 answers per question for MATH-500, 9 for AMC23 and 8 for AIME24 and AIME25. You used 16.
- I used vLLM 0.10.0 with the V0 engine and one answer per request, in half precision (fp16), on two T4 cards, which do not support bf16. `swap/evaluate.py` uses the V1 engine by default and asks for all 16 answers at once. Temperature 0.6 and top-p 0.95 are the same.
- I added the last two rounds of the original model on AMC23 and AIME after I had seen the first scores. I fixed the rule before they ran and used both. Without them the gain is also 1.6 points.
- The intervals only cover the choice of questions.
- I did not rerun GPQA, LiveCodeBench, the larger models or the training.

## Files

- `original.csv`, `swap.csv`: every answer used, with test, question, round, correct or not (your scorer), and token count. The answer texts and the scripts that generated them are not here.
- `check_swap.py`: makes the table, the intervals and the 16,384 comparison from these two files. Needs only Python 3.
- `check_code.py`: runs the lines of your training code on small made-up inputs. Needs torch, numpy and pyyaml: `python3 check_code.py PATH_TO_SwAP`.
- `output.txt`: the output of both.

If you think there is a mistake in our work, kindly let us know here. We will check it again and correct it.

If you use any of these notes, please credit Sunny Raghvendra Singh (@beartester34).
