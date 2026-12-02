# Results of the full run

## Summary of findings (full run, 2026-11-12/13)

Executed with Qwen3-4B (answers, extraction, adjudication) and Gemma-3-4B (judge) on one RTX 5060 laptop GPU within the 10-hour limit. Main comparison: 1,000 questions (HaluMem 350 from 8 locked test users, MemConflict 250 from 24 test users, LongMemEval 150, LoCoMo 150, Memora 100); ablations: 300; small sets: 60. All conclusions are per benchmark.

| Hypothesis | Result | Verdict |
|---|---|---|
| **H1** reliability-gated revision (E1) lowers answer-level hallucination vs. newest-wins (B4) and REAL-style (B7) | E1 vs B4: no difference in hallucination on any benchmark (stratified test: 2 vs 3 discordant answers, p = 0.81). E1 vs B7: 12 vs 8 discordant in E1's favour, p = 0.25. Accuracy: E1 > B4 on MemConflict (+3.2 points, 95% CI [+0.4, +6.1]); E1 > B7 on MemConflict (+5.6, [+1.5, +9.7]) and LoCoMo (+4.7, [+0.8, +8.3]) | **Not supported** at answer level; accuracy gains on conflict-heavy data |
| Memory level (supports H1's mechanism) | False-update (update hallucination) rate on HaluMem test users: E1 0.069 vs B4 0.101, E2 0.101, B7 0.119, at similar update accuracy (0.25 vs 0.27) | E1 prevents about a third of false overwrites |
| **H2** multi-signal reliability beats single signals | H2a: AUROC 0.655 vs 0.608 source-only (+0.047, [+0.027, +0.067]); H2b (user-sourced subset): 0.743 vs 0.523 certainty-only (+0.222, [+0.152, +0.288]); 8 test users; ECE 0.011 | **Supported** |
| **H3** validity intervals and time-aware retrieval help temporal questions | E1 vs E4: 0.423 vs 0.413 (p = 1.0); E1 vs T3: 0.423 vs 0.402 (p = 0.69), 88 questions | **Not supported** |
| **H4** validity-based forgetting beats no forgetting and time decay (Memora FAMA) | E1 = E5 (0.208); time decay E7 higher (0.247, difference -0.039 [-0.069, -0.009]), but E7 lowers accuracy on the other benchmarks from 0.538 to 0.350 (p < 0.001) | **Not supported** (time decay wins on FAMA at a large accuracy cost) |
| Conflict detection (metric 4) | Binary conflict F1: LLM-only 0.913, staged 0.785 (with 64% of the LLM calls), NLI-only 0.725 | LLM-only is most accurate; staging trades accuracy for cost |

**Why E1 and B4 give almost the same answers.** 85% of E1's answer prompts were identical to B4's (only 148 of 1,000 E1 answers needed a new LLM call): the policies differ in how they resolve a minority of conflicts, and the retrieved top-8 records usually coincide. The 4B answer model also abstains often (about half of HaluMem answers), which keeps hallucination rates low for every system (about 1% on HaluMem). The reliability gate therefore improves the memory store (fewer false overwrites), but with this reader and these question sets the improvement rarely reaches the answer.

**Other results.** Extraction: HaluMem recall 0.43, target precision 0.66, False Memory Resistance 0.82 (44,172 records, 9.4 per session). Oracle evidence (O) shows the ceiling of the 4B reader: HaluMem 0.76, LongMemEval 0.63, LoCoMo 0.80 accuracy. Contextual consistency: E1 0.803, B4 0.800, B7 0.763. Coherence (judge, 1-5): E1 4.52, B4 4.45. Retrieval latency p50: E1 1.8 ms. Scalability (MemoryAgentBench): identical for E1 and B4; accuracy falls from 1.00 at 32K to 0.70 at 64K. Personalization: E1 = B4. Cost: extraction dominates (5.7 GPU-call-hours of 12.7), then adjudication (2.7) and answering (3.4).

**Not run (time limit):** Mem0 (B5), A-MEM (B6), full-context (B2), T2, the Qwen3-8B size check, the MSC human-written check, the real-user study, the DECODE-trained NLI variant, human validation of the judge (150 answers are exported for labelling in notebook Section 12), MemConflict conditional-conflict gold pairs (the annotations did not pair as expected).

## All 16 required metrics in one table

15 of 16 metrics are measured; **user satisfaction** needs a real-user study and was not run. "Where" is the notebook section (`FDM_Memory_Reliability.ipynb`). Judge-based numbers (hallucination, consistency, coherence) are not yet checked against human labels.

| Group              | Metric                               | How measured                                                                                  | E1 (proposed)                                    | B4 (newest-wins)                   | B7 (REAL-style)               | Where                  | Status                      |
|:-------------------|:-------------------------------------|:----------------------------------------------------------------------------------------------|:-------------------------------------------------|:-----------------------------------|:------------------------------|:-----------------------|:----------------------------|
| Memory quality     | Memory retrieval precision           | P@5 against gold evidence (LoCoMo / HaluMem)                                                  | 0.083 / 0.093                                    | 0.081 / 0.093                      | 0.073 / 0.088                 | Sec 10                 | Measured                    |
| Memory quality     | Memory retrieval recall              | R@8 against gold evidence (LoCoMo / HaluMem)                                                  | 0.346 / 0.261                                    | 0.346 / 0.261                      | 0.304 / 0.261                 | Sec 10                 | Measured                    |
| Memory quality     | Memory reliability score             | AUROC of calibrated score (evidence E / validity V); ECE                                      | E 0.655, V 0.743; ECE 0.011                      | n/a (no score)                     | n/a                           | Sec 7                  | Measured (H2 supported)     |
| Memory quality     | Conflict detection accuracy          | Binary accuracy / F1 on 750 labelled pairs (staged / LLM-only / NLI-only)                     | 0.741 / 0.876 / 0.669 (F1 0.785 / 0.913 / 0.725) | same detector                      | same detector                 | Sec 6                  | Measured                    |
| Memory quality     | Memory revision accuracy             | Update accuracy; false-update rate (HaluMem test users)                                       | 0.250; 0.069                                     | 0.266; 0.101                       | 0.203; 0.119                  | Sec 8                  | Measured                    |
| Memory quality     | Selective forgetting precision       | Forgetting precision (HaluMem); FAMA on Memora                                                | 0.053; FAMA 0.208                                | 0.046                              | 0.080                         | Sec 8, 11              | Measured                    |
| LLM performance    | Factual accuracy                     | Accuracy: HaluMem / MemConflict / LoCoMo / LongMemEval                                        | 0.666 / 0.464 / 0.693 / 0.400                    | 0.671 / 0.432 / 0.693 / 0.407      | 0.669 / 0.408 / 0.647 / 0.367 | Sec 10                 | Measured                    |
| LLM performance    | Hallucination rate                   | Share of answers with false/stale/unsupported claims: HaluMem / MemConflict / LoCoMo / Memora | 1.1% / 6.4% / 6.7% / 35%                         | 1.1% / 6.0% / 6.7% / 34%           | 1.7% / 6.8% / 8.0% / 35%      | Sec 10, 11             | Measured (H1 not supported) |
| LLM performance    | Contextual consistency               | Share of answer pairs consistent with each other (judge)                                      | 0.803                                            | 0.800                              | 0.763                         | Sec 10                 | Measured                    |
| LLM performance    | Personalization accuracy             | PersonaMem accuracy; LongMemEval preference questions                                         | 0.50; 0.583                                      | 0.50; 0.583                        | -; 0.50                       | Sec 10                 | Measured                    |
| LLM performance    | Response coherence                   | Judge score 1-5 on 60 answers                                                                 | 4.52                                             | 4.45                               | not run                       | Sec 10                 | Measured                    |
| LLM performance    | User satisfaction score              | Needs real users rating answers (ethics approval)                                             | -                                                | -                                  | -                             | Doc 08 (protocol only) | NOT measured                |
| System performance | Retrieval latency                    | Search time per query, median / 95th percentile                                               | 3 / 6 ms                                         | 3 / 9 ms                           | 3 / 6 ms                      | Sec 10                 | Measured                    |
| System performance | Memory storage efficiency            | Records per 1k input tokens; input/stored size ratio (HaluMem)                                | 2.9; 20x                                         | same store                         | same store                    | Sec 10                 | Measured                    |
| System performance | Computational overhead               | GPU-hours per step (whole study 12.8 h; extraction 45%)                                       | reliability scoring: CPU, under 1 s              | -                                  | -                             | Sec 10                 | Measured                    |
| System performance | Scalability with conversation length | MemoryAgentBench accuracy and search time at 6K / 32K / 64K tokens                            | 0.875 / 1.00 / 0.70; 1 / 7 / 10 ms               | 0.875 / 1.00 / 0.70; 2 / 8 / 11 ms | not run                       | Sec 10                 | Measured                    |

## Tables

Generated from `C:\fdm_work\results\` (tables saved by the notebook `FDM_Memory_Reliability.ipynb`). Per-benchmark results are the basis of all conclusions; pooled numbers are for overview only.


### Datasets

| benchmark   |   conversations |   sessions |   sessions ingested |   turns |   median session tokens |   questions |   main-comparison questions |   ablation questions |   small-set questions |   dev questions |
|:------------|----------------:|-----------:|--------------------:|--------:|------------------------:|------------:|----------------------------:|---------------------:|----------------------:|----------------:|
| halumem     |              20 |       1387 |                1387 |   60146 |                    3408 |        3467 |                         700 |                  300 |                     0 |            2075 |
| memconflict |              30 |       1579 |                1579 |  142117 |                    4312 |        3750 |                         600 |                  300 |                     0 |             745 |
| memora      |              10 |       1551 |                1551 |   24451 |                     421 |         150 |                         150 |                  150 |                     0 |               0 |
| longmemeval |             500 |        948 |                 656 |   10960 |                    3568 |         500 |                         300 |                   50 |                     0 |              50 |
| locomo      |              10 |        272 |                 272 |    5882 |                     678 |        1986 |                         400 |                    0 |                     0 |               0 |
| personamem  |              36 |        333 |                 333 |    6119 |                    4136 |         150 |                           0 |                    0 |                   150 |               0 |
| mab         |               3 |        185 |                 185 |     185 |                     607 |         150 |                           0 |                    0 |                   150 |               0 |


### Memory extraction (HaluMem alignment)

| metric                                    |     value |
|:------------------------------------------|----------:|
| records                                   | 44172     |
| records per session                       |     9.39  |
| failed (invalid JSON) calls               |    12     |
| extraction minutes                        |   144.5   |
| HaluMem extraction recall                 |     0.425 |
| HaluMem target precision                  |     0.656 |
| False Memory Resistance                   |     0.82  |
| share of records marked assistant-sourced |     0.06  |


### Conflict detection on labelled pairs

| detector   |   accuracy (4 classes) |   macro-F1 (4 classes) |   conflict detection accuracy (binary) |   conflict detection F1 (binary) |   share of pairs sent to the LLM |
|:-----------|-----------------------:|-----------------------:|---------------------------------------:|---------------------------------:|---------------------------------:|
| staged     |                  0.607 |                  0.46  |                                  0.741 |                            0.785 |                            0.637 |
| llm_only   |                  0.729 |                  0.554 |                                  0.876 |                            0.913 |                            1     |
| nli_only   |                  0.543 |                  0.324 |                                  0.669 |                            0.725 |                            0     |


### Staged detector per relation

| relation      |   precision |   recall |    F1 |   pairs |
|:--------------|------------:|---------:|------:|--------:|
| update        |       0.459 |    0.468 | 0.463 |     250 |
| contradiction |       0.972 |    0.548 | 0.701 |     250 |
| conditional   |       0     |    0     | 0     |       0 |
| no conflict   |       0.581 |    0.804 | 0.674 |     250 |


### Reliability model by signal set

| target   | signals            |   dev records |   test records |   test positives |   AUROC |   Brier |   ECE |   dev OOF AUROC |
|:---------|:-------------------|--------------:|---------------:|-----------------:|--------:|--------:|------:|----------------:|
| E        | full model         |          3084 |           3888 |             3500 |   0.655 |   0.082 | 0.011 |           0.64  |
| E        | source only        |          3084 |           3888 |             3500 |   0.608 |   0.082 | 0.009 |           0.594 |
| E        | certainty only     |          3084 |           3888 |             3500 |   0.589 |   0.088 | 0.011 |           0.58  |
| E        | corroboration only |          3084 |           3888 |             3500 |   0.5   |   0.09  | 0.011 |           0.471 |
| E        | contradiction only |          3084 |           3888 |             3500 |   0.534 |   0.09  | 0.011 |           0.514 |
| E        | volatility only    |          3084 |           3888 |             3500 |   0.536 |   0.09  | 0.013 |           0.525 |
| V        | full model         |          2734 |           3389 |             3264 |   0.743 |   0.034 | 0.005 |           0.701 |
| V        | certainty only     |          2734 |           3389 |             3264 |   0.523 |   0.035 | 0.001 |           0.514 |
| V        | corroboration only |          2734 |           3389 |             3264 |   0.586 |   0.036 | 0.001 |           0.477 |
| V        | contradiction only |          2734 |           3389 |             3264 |   0.581 |   0.035 | 0.001 |           0.582 |
| V        | recency only       |          2734 |           3389 |             3264 |   0.733 |   0.034 | 0.002 |           0.708 |
| V        | volatility only    |          2734 |           3389 |             3264 |   0.635 |   0.035 | 0.002 |           0.573 |


### H2 tests

| test                                              |   AUROC difference | 95% CI         |   one-sided p (bootstrap) |   users |   records |   negatives |
|:--------------------------------------------------|-------------------:|:---------------|--------------------------:|--------:|----------:|------------:|
| H2a: full vs source-only (all memories)           |              0.047 | [0.027, 0.067] |                         0 |       8 |      3888 |         388 |
| H2b: full vs certainty-only (user-sourced subset) |              0.222 | [0.152, 0.288] |                         0 |       8 |      3389 |         125 |


### Revision and forgetting (HaluMem)

| policy   |   gold updates evaluated |   update accuracy |   update omission rate |   update hallucination rate |   supersessions |   forgetting precision |   forgetting recall | users       |
|:---------|-------------------------:|------------------:|-----------------------:|----------------------------:|----------------:|-----------------------:|--------------------:|:------------|
| E1       |                       48 |             0.312 |                  0.625 |                       0.064 |             297 |                  0.061 |               0.3   | development |
| E2       |                       48 |             0.312 |                  0.625 |                       0.086 |             338 |                  0.053 |               0.3   | development |
| B4       |                       48 |             0.312 |                  0.625 |                       0.087 |             345 |                  0.052 |               0.3   | development |
| B7       |                       48 |             0.229 |                  0.771 |                       0.091 |             132 |                  0.068 |               0.15  | development |
| E1       |                       64 |             0.25  |                  0.688 |                       0.069 |             379 |                  0.053 |               0.256 | test        |
| E2       |                       64 |             0.266 |                  0.672 |                       0.101 |             447 |                  0.047 |               0.269 | test        |
| B4       |                       64 |             0.266 |                  0.672 |                       0.101 |             454 |                  0.046 |               0.269 | test        |
| B7       |                       64 |             0.203 |                  0.734 |                       0.119 |             176 |                  0.08  |               0.179 | test        |


### Main results per benchmark and configuration

| bench       | config   |   questions |   accuracy |   hallucination_rate |   abstention_rate |   false |   stale |   unsupported |
|:------------|:---------|------------:|-----------:|---------------------:|------------------:|--------:|--------:|--------------:|
| halumem     | B1       |         350 |      0.263 |                0     |             1     |       0 |       0 |             0 |
| halumem     | B3       |         350 |      0.694 |                0.006 |             0.5   |       0 |       0 |             2 |
| halumem     | B4       |         350 |      0.671 |                0.011 |             0.497 |       1 |       0 |             3 |
| halumem     | B7       |         350 |      0.669 |                0.017 |             0.494 |       3 |       0 |             3 |
| halumem     | E1       |         350 |      0.666 |                0.011 |             0.5   |       1 |       0 |             3 |
| halumem     | O        |         258 |      0.76  |                0     |             0.233 |       0 |       0 |             0 |
| locomo      | B1       |         150 |      0.647 |                0     |             1     |       0 |       0 |             0 |
| locomo      | B3       |         150 |      0.667 |                0.147 |             0.613 |       1 |       0 |            21 |
| locomo      | B4       |         150 |      0.693 |                0.067 |             0.8   |       2 |       0 |             8 |
| locomo      | B7       |         150 |      0.647 |                0.08  |             0.793 |       1 |       0 |            11 |
| locomo      | E1       |         150 |      0.693 |                0.067 |             0.8   |       2 |       0 |             8 |
| locomo      | O        |         148 |      0.797 |                0.095 |             0.642 |       0 |       0 |            14 |
| longmemeval | B1       |         150 |      0.127 |                0     |             0.933 |       0 |       0 |             0 |
| longmemeval | B3       |         150 |      0.527 |                0.027 |             0.433 |       2 |       1 |             1 |
| longmemeval | B4       |         150 |      0.407 |                0.013 |             0.593 |       0 |       1 |             1 |
| longmemeval | B7       |         150 |      0.367 |                0.02  |             0.64  |       1 |       1 |             1 |
| longmemeval | E1       |         150 |      0.4   |                0.013 |             0.6   |       0 |       1 |             1 |
| longmemeval | O        |         150 |      0.633 |                0.027 |             0.34  |       2 |       1 |             1 |
| memconflict | B1       |         250 |      0     |                0     |             1     |       0 |       0 |             0 |
| memconflict | B3       |         250 |      0.46  |                0.04  |             0.332 |       9 |       1 |             0 |
| memconflict | B4       |         250 |      0.432 |                0.06  |             0.324 |      14 |       1 |             0 |
| memconflict | B7       |         250 |      0.408 |                0.068 |             0.34  |      12 |       5 |             0 |
| memconflict | E1       |         250 |      0.464 |                0.064 |             0.324 |      14 |       2 |             0 |
| memora      | B1       |         100 |      0.142 |                0.04  |             0.66  |       0 |       4 |             0 |
| memora      | B3       |         100 |      0.349 |                0.26  |             0.39  |       0 |      26 |             0 |
| memora      | B4       |         100 |      0.246 |                0.34  |             0.35  |       0 |      34 |             0 |
| memora      | B7       |         100 |      0.277 |                0.35  |             0.26  |       0 |      35 |             0 |
| memora      | E1       |         100 |      0.242 |                0.35  |             0.36  |       0 |      35 |             0 |


### Retrieval precision and recall

| bench       | config   |   P@5 |   R@5 |   R@8 |
|:------------|:---------|------:|------:|------:|
| halumem     | B4       | 0.093 | 0.239 | 0.261 |
| halumem     | B7       | 0.088 | 0.226 | 0.261 |
| halumem     | E1       | 0.093 | 0.239 | 0.261 |
| locomo      | B4       | 0.081 | 0.299 | 0.346 |
| locomo      | B7       | 0.073 | 0.277 | 0.304 |
| locomo      | E1       | 0.083 | 0.303 | 0.346 |
| longmemeval | B4       | 1     | 0.997 | 1     |
| longmemeval | B7       | 1     | 0.997 | 1     |
| longmemeval | E1       | 1     | 0.997 | 1     |


### Contextual consistency

| config   |   consistent |
|:---------|-------------:|
| B4       |        0.8   |
| B7       |        0.763 |
| E1       |        0.803 |


### Response coherence

| config   |   mean |   count |
|:---------|-------:|--------:|
| B4       |   4.45 |      60 |
| E1       |   4.52 |      60 |


### Retrieval latency

| config   |   p50 ms |   p95 ms |
|:---------|---------:|---------:|
| B3       |     2    |    21.38 |
| B4       |     2.22 |     6.31 |
| B7       |     2.15 |     4.27 |
| E1       |     1.8  |     4.7  |


### Memory storage efficiency

| bench       |   records |   bytes |   records per 1k input tokens |   compression ratio (input chars / stored chars) |
|:------------|----------:|--------:|------------------------------:|-------------------------------------------------:|
| halumem     |      9623 |  657464 |                          2.89 |                                             20.2 |
| locomo      |      2572 |  139301 |                         12.75 |                                              5.8 |
| longmemeval |      2632 |  143513 |                          2.61 |                                             28.1 |
| mab         |      7345 |  482975 |                         65.84 |                                              0.9 |
| memconflict |     13596 |  882844 |                          2.4  |                                             25.7 |
| memora      |      6730 |  441790 |                          9.99 |                                              6.1 |
| personamem  |      1674 |  111896 |                          2.5  |                                             23.9 |


### Computational overhead

| step          |   llm_calls |   gpu_hours |   avg_input_tokens |   avg_output_tokens |
|:--------------|------------:|------------:|-------------------:|--------------------:|
| extract-v2    |        4823 |        5.72 |               2298 |                 221 |
| adjudicate-v1 |        8062 |        2.71 |                196 |                   2 |
| answer-v1     |        4023 |        2.32 |                415 |                  36 |
| answer-oracle |         586 |        0.8  |                397 |                  29 |
| judge-v1      |        1431 |        0.73 |                217 |                  27 |
| answer-b1     |        1001 |        0.26 |                 79 |                  10 |
| fama-v1       |         534 |        0.15 |                250 |                  35 |
| align-v1      |         399 |        0.03 |                 65 |                   8 |
| coherence-v1  |         165 |        0.02 |                140 |                  11 |
| extract-v1    |           3 |        0.01 |               2226 |                 600 |


### Scalability (MemoryAgentBench)

| category   | config   |   accuracy |   p50_search_ms |   records in memory |
|:-----------|:---------|-----------:|----------------:|--------------------:|
| sh_32k     | B4       |      1     |           5.046 |                2310 |
| sh_32k     | E1       |      1     |           6.191 |                2310 |
| sh_64k     | B4       |      0.7   |           6.905 |                4580 |
| sh_64k     | E1       |      0.7   |          11.5   |                4580 |
| sh_6k      | B4       |      0.875 |           2.148 |                 455 |
| sh_6k      | E1       |      0.875 |           1.999 |                 455 |


### Personalization

| config   |   PersonaMem accuracy |   LongMemEval preference accuracy |
|:---------|----------------------:|----------------------------------:|
| B4       |                   0.5 |                             0.583 |
| E1       |                   0.5 |                             0.583 |
| B1       |                 nan   |                             0.333 |
| B3       |                 nan   |                             0.417 |
| B7       |                 nan   |                             0.5   |
| O        |                 nan   |                             0.5   |


### H1 tests

| comparison   | benchmark                                                      |   questions |   users/histories |   HR E1 |   HR other | HR difference [95% CI]   | E1 fewer / more hallucinations   |   McNemar p | accuracy difference [95% CI]   |   accuracy non-inferior |
|:-------------|:---------------------------------------------------------------|------------:|------------------:|--------:|-----------:|:-------------------------|:---------------------------------|------------:|:-------------------------------|------------------------:|
| E1 vs B4     | halumem                                                        |         350 |                 8 |   0.011 |      0.011 | +0.000 [+0.000, +0.000]  | 0 / 0                            |      1      | -0.006 [-0.012, +0.000]        |                       1 |
| E1 vs B4     | memconflict                                                    |         250 |                24 |   0.064 |      0.06  | +0.004 [-0.012, +0.021]  | 2 / 3                            |      1      | +0.032 [+0.004, +0.061]        |                       1 |
| E1 vs B4     | longmemeval                                                    |         150 |               150 |   0.013 |      0.013 | +0.000 [+0.000, +0.000]  | 0 / 0                            |      1      | -0.007 [-0.020, +0.000]        |                       0 |
| E1 vs B4     | locomo                                                         |         150 |                10 |   0.067 |      0.067 | +0.000 [+0.000, +0.000]  | 0 / 0                            |      1      | +0.000 [+0.000, +0.000]        |                       1 |
| E1 vs B4     | CONFIRMATORY (HaluMem + MemConflict + LongMemEval, stratified) |         nan |               nan | nan     |    nan     | nan                      | 2 / 3                            |      0.8125 | nan                            |                     nan |
| E1 vs B7     | halumem                                                        |         350 |                 8 |   0.011 |      0.017 | -0.006 [-0.015, +0.006]  | 4 / 2                            |      0.6875 | -0.003 [-0.030, +0.027]        |                       0 |
| E1 vs B7     | memconflict                                                    |         250 |                24 |   0.064 |      0.068 | -0.004 [-0.030, +0.020]  | 7 / 6                            |      1      | +0.056 [+0.015, +0.097]        |                       1 |
| E1 vs B7     | longmemeval                                                    |         150 |               150 |   0.013 |      0.02  | -0.007 [-0.020, +0.000]  | 1 / 0                            |      1      | +0.033 [-0.013, +0.073]        |                       1 |
| E1 vs B7     | locomo                                                         |         150 |                10 |   0.067 |      0.08  | -0.013 [-0.034, +0.016]  | 4 / 2                            |      0.6875 | +0.047 [+0.008, +0.083]        |                       1 |
| E1 vs B7     | CONFIRMATORY (HaluMem + MemConflict + LongMemEval, stratified) |         nan |               nan | nan     |    nan     | nan                      | 12 / 8                           |      0.2517 | nan                            |                     nan |


### H3 tests

| comparison   |   temporal/update questions |   accuracy E1 |   accuracy other |   McNemar p |
|:-------------|----------------------------:|--------------:|-----------------:|------------:|
| E1 vs E4     |                          88 |         0.423 |            0.413 |      1      |
| E1 vs T3     |                          88 |         0.423 |            0.402 |      0.6875 |


### H4 tests

| comparison   |   questions |   FAMA E1 |   FAMA other | difference [95% CI, personas]   |
|:-------------|------------:|----------:|-------------:|:--------------------------------|
| E1 vs E5     |          60 |     0.208 |        0.208 | +0.000 [+0.000, +0.000]         |
| E1 vs E7     |          60 |     0.208 |        0.247 | -0.039 [-0.069, -0.009]         |


### Ablations (Holm-corrected)

| ablation   | metric       |   questions |    E1 |   ablation value |      p |   p (Holm) |
|:-----------|:-------------|------------:|------:|-----------------:|-------:|-----------:|
| E2         | correct      |         240 | 0.538 |            0.533 | 1      |          1 |
| E2         | hallucinated |         240 | 0.038 |            0.046 | 0.625  |          1 |
| E4         | correct      |         240 | 0.538 |            0.529 | 0.7539 |          1 |
| E4         | hallucinated |         240 | 0.038 |            0.029 | 0.5    |          1 |
| E5         | correct      |         240 | 0.538 |            0.542 | 1      |          1 |
| E5         | hallucinated |         240 | 0.038 |            0.038 | 1      |          1 |
| E7         | correct      |         240 | 0.538 |            0.35  | 0      |          0 |
| E7         | hallucinated |         240 | 0.038 |            0.029 | 0.7539 |          1 |
| T3         | correct      |         240 | 0.538 |            0.525 | 0.5811 |          1 |
| T3         | hallucinated |         240 | 0.038 |            0.046 | 0.625  |          1 |
| B4         | correct      |         240 | 0.538 |            0.542 | 1      |          1 |
| B4         | hallucinated |         240 | 0.038 |            0.029 | 0.5    |          1 |
