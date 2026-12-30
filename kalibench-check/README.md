# KaliBench check

Paper: KaliBench (arXiv 2610.02206v1)
Authors' repo: https://github.com/RISys-Lab/KaliBench (commit `d0622a3`)

This goes with an issue in the authors' repo. "Your" and "you" mean the authors.

The base model matches. RedSage-Ins on all 5,000 questions gives a Total Score of 56.5 (unrestricted) and 69.4 (restricted). The paper has 56.36 and 69.31.

## 1. In hinted mode, the RL models beat the base model when they get the prompt from their training

The paper says that RedSage-K (GRPO) and RedSage-K (SFT+GRPO) slightly reduce the hinted Total Score relative to RedSage-Ins (-0.76 and -0.19). I ran the three models in hinted mode on the same random 1,000 test questions, with both prompts from `src/prompt.py`:

| Hinted Total Score | Paper (5,000 questions) | `strict` (1,000) | `thinking` (1,000) |
|---|---|---|---|
| RedSage-Ins | 89.53 | **89.1** | 87.1 |
| RedSage-K (GRPO) | 88.77 | 91.3 | **94.1** |
| RedSage-K (SFT+GRPO) | 89.34 | 85.0 | **95.4** |

`strict` is the default of `evaluate.py`. `thinking` has the system prompt from `src/train/grpo_kalibench.py`.

With `thinking`, GRPO is 5.0 points above the base model (95% interval 4.1 to 6.0) and SFT+GRPO is 6.3 points above it (5.4 to 7.3). This compares them with the base model on `strict`, its better prompt. 28 of the 1,000 correct commands are also in the training file. Without them the gains are 5.2 and 6.4.

With `strict`, the scorer finds no command in 121 of the 1,000 answers of SFT+GRPO. 82 of these do not contain the tool name. For example, the answer is `-tester --quiet --string=reconnect` where the correct command starts with `rfcomm-tester`. The chat template of this model opens `<think>`, but the `strict` prompt does not ask for any thinking. That could explain it, but I have not proven it.

**My question:** which `--output-policy` did you use for the RL rows in the paper? The training section says that you use the same prompt template as in evaluation, and the RLVR paragraph says that you extend it with `<think>`. The evaluation command in `docs/evaluation.md` does not set the option, so it runs `strict`, and the docs do not mention the option.

If the RL rows used `strict`, it may be worth running them again with `thinking` on all 5,000 questions. The sentence about hinted mode and the RLVR failure analysis in the appendix could change.

## 2. 186 of the 5,000 released correct commands lose a tool point or fail exact match

I gave your `score_one()` the released correct command for each question, as if a model had written it:

- **92 get no tool point**, because `tool_name` is not the first word of the command. In 77 of them the name has a slash, for example `aflplusplus/afl-clang++` for the command `afl-clang++ ...`. Others have a different name, for example `netexec` for `nxc ...`.
- **98 get no exact match**, because the options in the command and in `optional_args` are different for the scorer. For example, `dcfldd errlog=error.log if=source.bin of=output.bin skip=2048` has options without a dash.

So the released correct commands score 98.2% for tool accuracy and 98.0% for exact match, not 100%. I did not test if this changes the ranking of the models.

## What I did not check

- I used 1,000 of the 5,000 questions for the table above, and I chose to test the second prompt after I saw the first results. The intervals only cover the choice of questions. I ran three of the six cells twice. Two changed by less than 0.1 points, and SFT+GRPO with `strict` changed by 0.5.
- The paper limits the whole input to 8,192 tokens. The released code limits only the tool documentation, and I used the released code.
- I did not run the other models. I compared text with your scorer and did not execute any command.

## Settings

The authors' `src/evaluate.py`, not edited, started by `run_model.py` in this folder (batches of 1,000 questions for the table, one loaded model for several runs, a lower answer limit where a prompt would not fit). vLLM image `vllm/vllm-openai:qwen4`, BF16, temperature 0.2, seed 3407, candidate seed 42, 16,384 tokens of context and up to 8,192 for the answer. All prompts were built from the 5,000 questions first, then 1,000 were kept (Python `random.Random(1)`), so each prompt is the same as in a full run.

| Model | Revision on Hugging Face |
|---|---|
| RISys-Lab/RedSage-Qwen3-8B-Ins | `4f2b6c88f308a892953e52344f384df967ddb055` |
| RISys-Lab/RedSage-K-GRPO | `ee859c8d0149eda5624812a31f69ef7ee6793a1a` |
| RISys-Lab/RedSage-K-SFT-GRPO | `5c62b696cacb88a09a3b8151cf1dfef8ad56391b` |

SFT+GRPO ran on an RTX PRO 6000 and GRPO on an RTX PRO 4500. RedSage-Ins with `strict` ran on both: 89.02 and 89.07.

## Run it

```
git clone https://github.com/RISys-Lab/KaliBench
git -C KaliBench checkout d0622a3
python3 check_kalibench.py KaliBench
```

It needs only Python 3 and no GPU. It scores the saved answers in `answers/` with the authors' scorer. No command is executed. My output is in `output.txt`, with all 186 questions at the end.

If you think there is a mistake in our work, kindly let us know by opening an issue in this repo. We will check it again and correct it.

Sunny Raghvendra Singh (@beartester34). Found using AI tools in my own detection-and-fix workflow. The models ran on rented GPUs, and all counts were made in my own sandbox.
