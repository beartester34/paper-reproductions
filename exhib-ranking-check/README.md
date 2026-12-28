# EXHIB: A Benchmark for Realistic and Diverse Evaluation of Function Similarity in the Wild

arXiv 2604.01554v2, code at https://github.com/fan1192/EXHIB (commit `18e44f1`), data at Zenodo record 18488936. Checked on 28 December 2026.

The ranking notebook gives wrong ranks on the released Semantic lists. This could explain a problem in the Semantic table, but I cannot prove that without the authors' result files. I reported it to the authors in an issue in their repository. This is a copy of what I reported.

### 1. Semantic table: MRR@10 is lower than Recall@1

This is the case for 8 of the 9 models, for example Gemini with 0.33 and 0.30. With valid ranks and the same queries it is not possible, because every hit at rank 1 adds a full 1 to both. Rounding does not explain it, and swapping the two columns would fix these eight rows but break FCatalog.

`compute_ranking()` in `MRR@10 and Recall@K.ipynb` calculates the rank as `102 - rank`, which needs exactly 100 negatives per query. The Semantic list has 200 positive pairs but only 172 different left functions, and the notebook groups by left function. So 20 queries get 200 negatives and 4 get 300. This has three effects:

- The ranks of these 24 queries are 100 or 200 too low. A negative rank counts as a hit for Recall@1 and is subtracted from MRR@10. A rank of 0 makes MRR@10 infinite.
- Only the first positive pair of each left function is ranked, so 28 pairs are never used.
- Recall is divided by 200 pairs, but MRR by 172 queries.

The line `assert(len(neg_pred) == 100)` is commented out.

Your function on your list, with made-up scores:

| Scores | Recall@1 now | MRR@10 now | Recall@1 with patch | MRR@10 with patch |
|---|---|---|---|---|
| Perfect model | 0.860 | 0.859 | 1.000 | 1.000 |
| Random, 200 runs (mean Recall@1, median MRR@10) | 0.072 | 0.024 | 0.011 | 0.029 |

In 178 of the 200 random runs, MRR@10 is below Recall@1, like in the table. In the other 22 it is infinite.

If the paper used this notebook and these lists, all Recall@K and MRR@10 values for the Semantic Dataset need to be calculated again. In the table, Trex leads Gemini by 0.01 in Recall@1, which is about 2 of 200 pairs, and 24 queries are affected. So the order could change. This bug does not affect AUC.

**Patch:** each positive pair already has its own block of 100 negatives in your files, so you do not need new lists or model runs. The patch ranks each pair against its own block and checks that every block has 100. It needs the original row order of the files. If you prefer one query per left function, it needs a different fix.

**Ties:** with `method='max'`, a tie for the highest score counts as rank 1. The patch does not change this, but it would be good to mention it in the paper.

### 2. Obfuscation table: three rows do not fit the recall figure

Trex, SAFE and Zeek have the same value for Recall@1 and MRR@10. With Recall@5 and Recall@10 from your figure, MRR@10 has to be at least 0.342, 0.502 and 0.456, but the table has 0.32, 0.46 and 0.40. So the table and the figure cannot both be right. Could you check both?

### 3. Trex does not get micro-traces in this repo

The case study explains the Trex result with runtime behavior collected from each function. `trex_inference.py` fills `byte1` to `byte4` with `##` for every function, so the model only gets static code. This can be a normal way to run Trex, because it learned from micro-traces in pre-training. But then the explanation should be about pre-training, and not about traces of the tested functions. Did you use another version for the paper?

### 4. Text and tables

- Trex and Asm2Vec on Semantic: 0.69 and 0.63 in the text, 0.82 and 0.53 in the table.
- Massarelli et al.: 0.97 on Standard and 0.98 on Malware in the text. The highest values in the tables are 0.95 and 0.93.
- FunctionSimSearch on Firmware: (106 + 28) / 7,697 × 100 = 1.74 s per 100 functions, not 0.37.

### What I could not check

I did not find the similarity scores of the models for the Semantic Dataset in the repo or in `db_dataset5.tar.gz`, so I cannot give the correct Semantic values. I did not run the models.

## Run it

You need git and Python 3 with numpy, pandas and scipy. Run this in this folder.

```
git clone https://github.com/fan1192/EXHIB
git -C EXHIB checkout 18e44f1
curl -L -o db_dataset5.tar.gz "https://zenodo.org/api/records/18488936/files/db_dataset5.tar.gz/content"
python3 check_exhib.py EXHIB db_dataset5.tar.gz
```

Expected last line: `RESULT: REPRODUCED`. After `git -C EXHIB apply ../fix.diff`, the last line starts with `RESULT: FIXED`.

Found and fixed using AI tools in my own detection-and-fix workflow; all checks above were run in my own sandbox.
