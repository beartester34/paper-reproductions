# Revisiting Vul-RAG check

Paper: Revisiting Vul-RAG: Reproducibility and Replicability of RAG-based Vulnerability Detection with Open-Weight Models (arXiv 2606.04739v1)
Authors' repo: https://github.com/hs-esslingen-it-security/revisiting-Vul-RAG (commit `2bb273d`)

The benchmark is split by function pair, so one CVE can have some functions in the test set and others in the knowledge base. For 395 of the 586 test pairs (67.4%), the knowledge base of the same CWE has an entry from the same CVE. It is usually another function from that CVE, and it is never the same code pair as the one being tested.

Separately, 3 test pairs in CWE-416 (ids 3354, 3351 and 3108) have the same code in the knowledge base under a different CVE ID.

The overlap comes from the original Vul-RAG dataset, which this study reused unchanged on purpose, to compare the models under the same conditions. The Vul-RAG authors say that CVE-level overlap is expected with their split. They have also removed the 3 identical pairs from their repository since then: https://github.com/KnowledgeRAG4LLMVulD/KnowledgeRAG4LLMVulD/issues/2

**Why it matters when reading the results**

The retrieval finds these entries. For QwQ-32B, the first knowledge item is from the same CVE in 579 of 790 cases (395 pairs, vulnerable and patched version). I split the released outputs into the two groups:

| Pairwise accuracy | All pairs | CVE in the knowledge base | CVE not in it |
|---|---|---|---|
| QwQ-32B | 0.29 | 0.33 | 0.20 |
| DeepSeek-R1-32B | 0.29 | 0.32 | 0.23 |
| DeepSeek-R1-8B | 0.29 | 0.30 | 0.26 |
| Mean of the 15 models | 0.24 | 0.27 | 0.19 |

- 13 of the 15 models score higher on the pairs with overlap. The same 13 still do when I compare within each CWE and average the differences. The two exceptions are DeepSeek-Coder-V2 and Qwen2.5-Coder-3B.
- 13 of the 15 models are below the random baseline of 0.25 on the pairs without overlap.

The overall accuracies in the paper match the released outputs. For Qwen2.5-Coder-32B the paper gives the mean of three runs (0.26), and I used the first run (0.25). DeepSeek-Coder-V2 has results for 565 of the 586 pairs.

**What this does not show**

- It does not prove that the overlap causes the difference. The two groups are different pairs, and one group could be easier for another reason. A run without the same-CVE entries would test it.
- For 7 of the 15 models, the 95% range of the difference within the same CWE includes zero, so it could be chance. The ranges are in `output.txt`.
- The paper's main finding, that newer and larger models do not do much better, is still there in the full benchmark.
- 12 of the 191 pairs without overlap have their CVE in the knowledge base of another CWE, which the tool does not search for them.

**For people who use this data**

It helps to report the two groups separately. Leaving out knowledge entries from the CVE that is being tested would answer a different question: how well the tool works on a CVE it knows nothing about.

**Two small points in the paper**

- The text says that performance is highest for CWE-264 across all models and lowest for CWE-20. In the released outputs, CWE-264 is highest for 8 of the 15 models and CWE-20 is lowest for 9.
- The dataset table gives 152 training pairs for CWE-200. The knowledge file has 153, and the total of 2,317 also needs 153.

**Related work**

PatchCon (arXiv 2611.06583) already says that a pair-level split of PairVul can put the same CVE in training and test, and it reports its own results on unseen CVEs separately. The original Vul-RAG paper mentions same-CVE knowledge in its bad cases analysis (section 5.3).

## Run it

```
git clone https://github.com/hs-esslingen-it-security/revisiting-Vul-RAG
cd revisiting-Vul-RAG
git checkout 2bb273d
python3 /path/to/check_overlap.py
```

It needs only Python 3 and only reads files. My output is in `output.txt`. I did not run any model.

If you think there is a mistake in our work, kindly let us know by opening an issue in this repo. We will check it again and correct it.

Sunny Raghvendra Singh (@beartester34). Found using AI tools in my own detection-and-fix workflow; all checks above were run locally.
