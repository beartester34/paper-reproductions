# Paper reproductions

I check the numbers in AI and LLM-eval papers against the code and data the authors released. These are the ones I've checked so far.

Sunny Raghvendra Singh · [sunny@firstlightdog.com](mailto:sunny@firstlightdog.com)

| Paper | What I found | Note |
|---|---|---|
| KaliBench: LLM tool use on Kali Linux (arXiv 2610.02206) | The base model matches. In hinted mode the released RL models beat the base model by 5.0 and 6.3 points with the prompt from their training (1,000 questions); the paper has them slightly below it. 186 of 5,000 released correct commands lose a tool point or fail exact match. | [kalibench-check](kalibench-check/) |
| Revisiting Vul-RAG: Reproducibility and Replicability of RAG-based Vulnerability Detection with Open-Weight Models (arXiv 2606.04739) | 395 of the 586 test pairs have their own CVE in the knowledge base, inherited from the original dataset. Mean accuracy is 0.27 on those pairs and 0.19 on the others. | [revisiting-vul-rag-check](revisiting-vul-rag-check/) |
| DPrivBench: Benchmarking LLMs' Reasoning for Differential Privacy (arXiv 2604.15851) | All 176 numbers I could recount match the released files. Four small notes, none changes an average score. | [dpriv-bench-check](dpriv-bench-check/) |
| CellularS2-Bench: A Staged, Evidence-Grounded Benchmark for Cellular Network Security Reasoning (arXiv 2601.12716) | The evidence scorer passes every answer when a clause ID is empty: 100% in one table cell, 55.86% when I count by clause number. Released ConTester files keep the original labels. No reply yet. | [cellulars2-check](cellulars2-check/) |
| EXHIB: A Benchmark for Realistic and Diverse Evaluation of Function Similarity in the Wild (arXiv 2604.01554) | The ranking notebook gives wrong ranks on the Semantic lists, and the Semantic table has MRR@10 below Recall@1. Three Obfuscation rows do not fit the recall figure. No reply yet. | [exhib-ranking-check](exhib-ranking-check/) |
| VetScore: Risk-Weighted Fact Verification for Veterinary Long-Form QA with Citations (arXiv 2608.03675) | Text with no citations scores 1.0, where the paper says 0. The agreement values match all 1,200 segments, not the stated 1,022. No reply yet. | [vetscore-check](vetscore-check/) |
| Difference-in-Differences on a Censored Rating Scale Can Manufacture an Effect (arXiv 2608.27309) | Primary results match. The authors added two missing rating files. | [ability-levels-audit](ability-levels-audit/) |
| JudgeSense: A Benchmark for Prompt Sensitivity in LLM-as-a-Judge Systems (arXiv 2604.23478) | The author reproduced my reruns and credited the check in the errata. | [judgesense-check](judgesense-check/) |
| Validate, Diagnose, Distill: Meaning-First Evaluation of LLM Text Simplification for Accessible Psychosocial Counselling (arXiv 2612.23275) | Human-validation numbers match. Two script inputs are missing. No reply yet. | [meaning-first-simplification-check](meaning-first-simplification-check/) |
| corr-vs-ce-llm-judges-need-proper-scores-evals, Experiment 53 | Three calibrated results lose Holm significance when repeated groups share a bootstrap weight. No reply yet. | [corr-vs-ce-exp53-check](corr-vs-ce-exp53-check/) |
| Answer-Only Accuracy Measures the Wrong Construct: An Anti-Guessing Verification-Gap Protocol for Trustworthy Olympiad-Math Evaluation (arXiv 2612.02543) | 98 Stage B placeholder answers left in. Gap 21.35% → 19.82%. Main result holds. No reply yet. | [numina-hard-guess-check](numina-hard-guess-check/) |
| DEBISS-eval: Expert-Annotated Assessment of Brazilian Portuguese Debate Data for LLM Evaluation (arXiv 2612.01856) | Table 7 reports pairwise agreement as all-three agreement. Tables 12–13 don't reproduce. No reply yet. | [debiss-eval-check](debiss-eval-check/) |
| Multiplicity Amnesia and Paralysis in LLM Data Agents (arXiv 2612.15333) | Code uses a different test than the paper says. No live verdicts change; some replay results do. | [signal-guard-check](signal-guard-check/) |
| Confidently Wrong: Auditing Plausibility Bias in GUI Grounding Verifiers (arXiv 2612.07265) | All three leads are explained in the paper or supplement. | [confidently-wrong-check](confidently-wrong-check/) |
| Rubric-as-a-Variable: A Large-Scale Controlled Study of Rubric Design Properties and LLM-Judge Reliability (arXiv 2612.22475) | All three leads are explained. The author separately corrected the rankings on 18 Dec. | [rubric-as-a-variable-check](rubric-as-a-variable-check/) |
| The Mismeasure of Toxicity: Most Published Scores Cannot Be Identified, Reproduced, or Validated (arXiv 2612.13623) | Released tables match the headline numbers. | [mismeasure-of-toxicity-check](mismeasure-of-toxicity-check/) |
| Confident, Not Calibrated: Auditing System-One Decision Models and LLMs for Automated Triage (arXiv 2612.00235) | The numbers I could check match the released CSVs. | [trustgate-check](trustgate-check/) |
| Refusal Is Not Scored: A Coverage Limit in Content-Based Bias Evaluation (arXiv 2611.33690) | Released CSVs match the headline numbers. | [bias-eval-construct-validity-check](bias-eval-construct-validity-check/) |
| Behind Aggregate Scores: What Systematically Varying Arena-Hard's LLM Judge Reveals (arXiv 2610.30512) | The one bug I found was already reported by someone else. | [llm-judge-release-check](llm-judge-release-check/) |
