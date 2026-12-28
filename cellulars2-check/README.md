# CellularS2-Bench: A Staged, Evidence-Grounded Benchmark for Cellular Network Security Reasoning

arXiv 2601.12716v2, NeurIPS 2026 Evaluations and Datasets Track, code and results at https://github.com/Chelsiehi/CellularS2 (commit `b98e881`). Checked on 28 December 2026.

Most of the table values that I recounted match the released files. Five things do not fit, and some of them could come from older files in the repository. I reported this to the authors in an issue in their repository. This is a copy of what I reported ("you" and "your" are the authors).

### 1. All 222 answers pass the evidence check, but only 124 have all gold clauses among the retrieved items

The appendix says that a prediction is correct only if it includes the complete gold evidence set. `context_has_gold_clause()` in `stage3-tfcc-specanchor-kg.py` returns true when any retrieved item matches. It also has a bug: `cid in g` is always true when `clause_id` is empty.

This matters for `sonnet5/stage3_outputs_specfuion_specanchor/ccqa.json` (Claude Sonnet 5, +SpecAnchor). In all 222 records, the last four of the eight retrieved items have an empty `clause_id`. All 222 are marked as evidence-correct, and the table has 100.00%. With the saved retrieved items I get:

| Rule | Correct |
|---|---|
| Your function on the saved lists | 222 / 222 (100.00%) |
| Your function without the items that have an empty `clause_id` | 204 / 222 (91.89%) |
| All gold clause numbers retrieved | **124 / 222 (55.86%)** |

The items without a `clause_id` contain text, and I did not count evidence in that text. So 55.86% is my count by clause number and not a corrected score. I also cannot see which script made this file, but your function gives exactly the 222 in it.

For example, `CCQA-0007` (4G NAS) needs clauses 8.3.1.3 and 8.3.2.3. The retrieved clauses are 8.3.12.5, 8.3.6.12, 8.3.20.6 and 8.3.17.3, and `evidence_correct` is true.

`evidence_in_top_k()` in the TFQA script, which the CCQA scripts also use, accepts any match too. The other CCQA files do not have the retrieved items, so I cannot check them. The full system of Claude Sonnet 5 and GPT-5.6 Terra also has 100.00% there.

### 2. The released ConTester files still have the original labels

The appendix says that you kept 320 ConTester pairs, and that all results reported for CellularS2-ARI use the verified and corrected subsets. In `Result/data`, 19 of the 23 ConTester files have 366 pairs, and 4 have only 36. None has 320. The labels in the 19 files are identical to the original `constester.txt`.

The appendix lists sample 333 as "Corrected to Not Semantically Equivalent" ("the attach attempt counter is equal to 5" and "the UE should set the attach attempt counter to 5"). It still has label 1 in all 19 files. The three systems with 100.00% in the last column (Claude Sonnet 5, DeepSeek-V3.2-Exp and Qwen3-Plus) also answer 1 there, and this is counted as correct. With the corrected label, these files could not give 100%. I could not find the corrected 320 pairs in the repo.

### 3. Some rows compare different numbers of questions

For Qwen3-Plus on CCQA, the four printed values match these files:

| | Base | SpecFusion | +SpecAnchor | Full |
|---|---|---|---|---|
| Printed score | 12.61% | 36.36% | 50.00% | 90.99% |
| Correct / questions | 28 / 222 | 8 / 22 | 11 / 22 | 202 / 222 |

The two values in the middle use the same 22 questions. The table does not say this, so a reader will compare them with the other two. Qwen3-Plus and DeepSeek-V3.2-Exp on ConTester have the same problem (36 pairs in the middle, 366 at the end). All 36 pairs have label 0.

### 4. Claude Sonnet 5 on CCQA: 90.00% in the table, 67.12% in the file

`sonnet5/stage3_outputs_specfuion_specanchor_kg/ccqa.json` has 149 of 222 answers with score 2, the same number as +SpecAnchor. Is 90.00% from another run?

### 5. DeepSeek vulnerability labeling: one block is there twice

In `deepseek_stage3/multi_unit_stage3_ari.json`, records 51 to 100 and 101 to 150 are the same 5G RRC questions, and the 5G NAS questions are missing. So the file has 100 different questions and not 150. Is there a file with all three specifications?

## Run it

You need git and Python 3, nothing else. Run this in this folder.

```
git clone https://github.com/Chelsiehi/CellularS2
git -C CellularS2 checkout b98e881
python3 check_cellulars2.py CellularS2
```

`output.txt` has the output I got. I did not run the models or the judge again.

Found using AI tools in my own detection-and-fix workflow; all checks above were run in my own sandbox.
