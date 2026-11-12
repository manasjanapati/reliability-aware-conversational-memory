# Research Hypotheses

Four hypotheses test the core research questions. RQ5 (cost and scalability) is descriptive and has no hypothesis. All hypotheses are tested once, on the locked test users and test subsets, after the configuration is frozen.

## H1 (RQ1): Reliability-gated revision reduces hallucination

- **H1 (alternative):** reliability-gated revision yields a lower memory-induced hallucination rate than recency-based revision, at equal or higher factual accuracy.
- **H1-0 (null):** the hallucination rate of reliability-gated revision is not lower than that of recency-based revision.
- **Comparison:** full framework (E1) against B4 (same pipeline with newest-wins revision) and B7 (REAL-style: certainty-only confidence, validity intervals, non-destructive versioning); ablation E3; also reported against B1-B3, B5, B6.
- **Primary metric:** hallucination rate HR, with stale, false and unsupported counts.
- **Guard metric:** factual accuracy must not fall (non-inferiority: the 95% confidence interval of the accuracy difference must not lie below zero by more than 2 percentage points).
- **Benchmarks:** HaluMem test users, LoCoMo (including adversarial questions), LongMemEval abstention and knowledge-update questions, MemConflict test users.
- **Confirmatory set (for power):** HaluMem's 8 test users alone give few independent clusters, so the confirmatory test of H1 is stratified over three benchmarks: HaluMem (8 test users), MemConflict (24 test users) and LongMemEval (about 270 test questions of the oracle setting, each with its own history), giving about 300 independent histories. Results are still reported per benchmark and never averaged.
- **Measurement:** hallucination rate is judge-scored (status "Anchored" in `02_Requirements.md`); H1 is tested only if the judge reaches Cohen's kappa of at least 0.7 against the 150 hand-labelled answers.
- **Test:** stratified McNemar (Cochran-Mantel-Haenszel) test on paired per-question hallucination outcomes, with benchmark as stratum; per-benchmark McNemar tests; stratified cluster-bootstrap 95% confidence interval of the difference, resampling users or histories within each benchmark.
- **Decision:** H1 is supported if the stratified test is significant, the effect points the same way on each benchmark, no benchmark shows a significant increase in hallucination rate, and the accuracy guard holds on each benchmark.
- **Model-scale check (not confirmatory):** E1, B4 and the oracle reference are re-run end to end with Qwen3-8B (the main model is Qwen3-4B) on 300 HaluMem test questions; the direction and size of the E1 vs. B4 difference are reported.
- **Real-data check (not confirmatory):** E1, B4 and B7 are compared on the real-user memory study (Methodology Section 12.4).

## H2 (RQ2): Multiple signals predict validity beyond statement source

**Why H2 is split.** In HaluMem, most memories with E = 0 come from distractors, which by definition are content the assistant mentioned and the user never confirmed. The source signal (user vs. assistant) therefore nearly reproduces that label, so beating a certainty-only model on all memories would be trivial. H2 is tested in two parts, and the second part removes the source signal's advantage.

- **H2a (all memories):** the multi-signal model predicts validity better than the **source-only** model, the strongest single signal.
- **H2b (user-sourced subset):** on memories whose supporting turns are all from the user, where source is constant and cannot discriminate, the multi-signal model predicts validity better than the **certainty-only** model (mirrors REAL's confidence) and than the best other single-signal model (corroboration, recency/volatility or contradiction).
- **H2-0 (null):** the multi-signal model's AUROC is not higher than the source-only model's (H2a), or not higher than the certainty-only model's on the user-sourced subset (H2b).
- **User-sourced subset, labels:** E = 0 for extracted records that the four-outcome matching finds contradicted or unsupported although the supporting turns are the user's; V_t = 0 for user statements superseded by a later update (HaluMem update links); MemConflict static conflicts (a later false mention of a stable fact) as the transfer set. The number of positives and negatives in the subset is reported, and H2b is tested only if each class has at least 100 records on the test users; otherwise it is reported as exploratory.
- **Metrics:** AUROC (primary), Brier score, expected calibration error (ECE).
- **Benchmarks:** 8 locked HaluMem test users; transfer to MemConflict without retraining.
- **Test:** paired bootstrap of the AUROC difference, resampling users; DeLong's test as a check; per-fold mean ± sd on development users.
- **Secondary analysis (more users):** a cross-fitted analysis over all 20 HaluMem users, with the numeric model refit inside 5 user-grouped outer folds while features and prompts stay frozen. It is reported as secondary, because design choices were made while looking at the development users.
- **Decision:** H2 is supported only if H2a and H2b are both supported. If only H2a holds, the result is reported as "the combination helps mainly through statement source".

## H3 (RQ3): Temporal validity improves conflict detection and temporal QA

- **H3 (alternative):** validity intervals and time-aware retrieval improve conflict-detection F1 and temporal question accuracy over similarity-only and recency-only retrieval.
- **H3-0 (null):** no improvement in conflict-detection macro-F1 or temporal question accuracy.
- **Comparison:** full framework against ablation E4 (no validity intervals or time-aware retrieval) and temporal ablations T2-T4.
- **Metrics:** conflict-detection accuracy and macro-F1 (per type: dynamic, static, conditional), temporal and knowledge-update accuracy, separately for current-state and historical questions.
- **Benchmarks:** MemConflict, HaluMem update pairs, LongMemEval temporal-reasoning and knowledge-update questions.
- **Test:** McNemar's test for paired accuracies; bootstrap confidence interval for macro-F1.

## H4 (RQ4): Validity-based forgetting reduces reliance on obsolete memories

- **H4 (alternative):** validity-based forgetting reduces reliance on obsolete memories (higher FAMA) without lowering retrieval recall, compared with no forgetting and time-decay forgetting.
- **H4-0 (null):** FAMA is not higher than with no forgetting or time-decay forgetting.
- **Comparison:** full framework against E5 (no forgetting) and E7 (time-decay forgetting, MemoryBank-style).
- **Metrics:** FAMA (primary), forgetting precision and recall, retrieval recall (guard), personalization accuracy (guard).
- **Benchmarks:** Memora (weekly; monthly if budget allows), HaluMem, PersonaMem.
- **Test:** cluster bootstrap over personas or users for the FAMA difference; McNemar's test for paired correctness.

## Decision rules common to all hypotheses

- Significance level 0.05; the Holm correction is applied across the ablation comparisons.
- Effect sizes are always reported (difference with 95% confidence interval; discordant-pair odds ratio for McNemar's test).
- Results are reported per benchmark and never averaged across benchmarks.
- A hypothesis is supported only if the primary metric improves significantly on its main benchmark (for H1, on the stratified confirmatory set) and the guard metric does not degrade.
- Negative or mixed results are reported in full.

## Summary

| Hypothesis | RQ | Primary metric | Guard metric | Main comparison | Main benchmark |
| --- | --- | --- | --- | --- | --- |
| H1 | RQ1 | Hallucination rate | Factual accuracy | E1 vs. B4 (newest wins) and B7 (REAL-style) | HaluMem |
| H2 | RQ2 | AUROC | ECE | Multi-signal vs. source-only (all memories) and vs. certainty-only (user-sourced subset) | HaluMem test users |
| H3 | RQ3 | Conflict-detection macro-F1, temporal accuracy | Retrieval recall | E1 vs. E4, T1 vs. T2-T4 | MemConflict, LongMemEval |
| H4 | RQ4 | FAMA | Retrieval recall, personalization | E1 vs. E5 and E7 (time decay) | Memora |
