# AgentRobustBench check

Paper: AgentRobustBench: A Sim-to-Real Benchmark and Domain-Randomized RL Recipe for Tool-Use Agents (arXiv 2605.11928)
Authors' repo: https://github.com/WillChow66/AgentRobustBench (commit `bf148ac`)

**Result: the Transition result holds.** This goes with an issue in the authors' repo. "You" and "your" mean the authors.

I also tested something that worried me at first. The six error strings in the code ask the model to retry, and the strings in the appendix do not. So I tested if ToolRL-DR-Full needs this request for its gain. It does not. The gain is still there without the request.

## The Transition result

I ran ToolRL-Qwen2.5-3B, ToolRL-DR-Full and ToolRL-DR-Mixed on the 199 clean questions and on all six error types, with three versions of the error message:

| Transition accuracy | ToolRL | DR-Full | DR-Mixed | Gap closed by DR-Full |
|---|---|---|---|---|
| Printed in the paper | 32.3% | 41.2% | 42.6% | about 27% |
| Strings in `run_eval.py` | 30.5% | 39.2% | 39.9% | 26% |
| Strings in the appendix | 29.6% | 38.4% | 36.9% | 25% |
| `run_eval.py` strings without the last sentence (the retry request) | 26.8% | 35.8% | 35.6% | 24% |

DR-Full is 8.7, 8.7 and 9.0 points above ToolRL with the three versions. The 95% intervals are 5.8 to 11.9, 5.4 to 11.9 and 5.9 to 12.3.

For Timeout, 5xxErr and Malform, the last sentence is only "Please retry your request." I chose these three as the main test before the run. DR-Full is 6.0, 5.2 and 8.2 points better there.

The behavior fits your explanation too. After the error, ToolRL calls a tool again in 71% to 73% of the cases, and DR-Full in 84% to 88%, depending on the version.

## Two small things to fix

**1. The error strings in the appendix are not the ones in the code.** The appendix says that the six strings are listed verbatim, but none of them is the same as in `TRANSITION_ERROR_MESSAGES`. Your printed scores for each error type are closer to my run with the code strings (2.0 to 2.7 points away on average) than to my run with the appendix strings (5.5 to 6.7 points). So the paper probably used the code strings. Could you check this, make the appendix and the code the same, and mention that the messages ask for a retry?

**2. The BFCL scorer accepts calls without the required arguments.** The appendix says that BFCL needs the tool name and the required parameters. `_params_equal_bfcl()` only looks at the arguments that the model gives. All 32 BFCL questions in `clean.jsonl` have required arguments, and all 32 count as correct when I give the right tool name with no arguments at all. I scored my runs again with the required arguments checked, and the average over the six error types moves by at most 0.1 points. So it hardly changes the Transition result of these three models. I did not check the other models. The `tools` field still has the `required` list, so the scorer can use it.

## What I did not check

- This is one run of each version, on one GPU. Clean accuracy is 63.8% for ToolRL, 63.8% for DR-Full and 64.3% for DR-Mixed. The paper has 63.8%, 64.3% and 65.8%.
- The first answer of a model is not always the same between runs. I sent 32 requests at a time, which may be the reason, but I did not test that. The intervals only cover the choice of questions.
- I did not check the training, the other models, or the Observation, Action and Reward results.

## Settings

The authors' `scripts/run_eval.py`, not edited, started by `words.py` in this folder, which only replaces the six error messages. The exact messages are in `wordings.json`. Model server: vLLM (`vllm/vllm-openai:qwen4`), BF16, 8,192 tokens of context, temperature 0, 32 requests at a time, RTX 5080. In `output.txt`, `base` is ToolRL, `full` is DR-Full and `mixed` is DR-Mixed. `noretry` are the code strings without the last sentence. There is also a small control without an error, where the message is only "Please repeat your last tool call."

| Model | Revision on Hugging Face |
|---|---|
| chengq9/ToolRL-Qwen2.5-3B | `a86368cbd36458b79bfb23e5ec3134fd5d675b64` |
| willchow66/ToolRL-DR-Full-Qwen2.5-3B | `caf3c8dfd3f9914d056892c3ab740d35ee9a0eab` |
| willchow66/ToolRL-DR-Mixed-Qwen2.5-3B | `c93ea7730b10cb0c16025705f2753859ec639a5e` |

## Run it

```
git clone https://github.com/WillChow66/AgentRobustBench
git -C AgentRobustBench checkout bf148ac
python3 check_agentrobustbench.py AgentRobustBench
```

It needs only Python 3 and no GPU, and takes a few minutes. It scores the saved tool calls in `answers/`. `question` is the line number in `clean.jsonl`, counted from 0. E-mail addresses and key-like strings are replaced by a short hash, in the calls and in the correct answers alike. The scores are the same as without this.

If you think there is a mistake in our work, kindly let us know by opening an issue in this repo. We will check it again and correct it.

Sunny Raghvendra Singh (@beartester34). Found using AI tools in my own detection-and-fix workflow. The models ran on a rented GPU, and all counts were made in my own sandbox.
