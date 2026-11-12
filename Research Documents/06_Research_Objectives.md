# Research Objectives

Six objectives, each with a concrete deliverable and a completion criterion.

| Objective | Description | Deliverable | Completion criterion | RQs | Benchmarks |
| --- | --- | --- | --- | --- | --- |
| **O1** Evaluation harness | Build a reproducible harness covering seven of the eight surveyed benchmarks (HaluMem, MemConflict, Memora, LongMemEval, LoCoMo, PersonaMem, MemoryAgentBench) with fixed models, prompts, seeds and a dataset manifest. STALE is optional because only its generation scripts are public. | Dataset adapters, metric implementations, run logger, dataset manifest | All seven benchmarks load into the common format with reproduced counts; all 16 metrics computable on a baseline run | RQ1-RQ5 | All seven |
| **O2** Structured memory representation | Design a memory record holding subject, attribute, value, memory type, volatility, condition, statement source, evidence type, certainty, validity interval, recording time, provenance, reliability and status. | Memory schema and LLM extractor | Extraction recall, target precision and False Memory Resistance reported on HaluMem | RQ2, RQ3 | HaluMem, LongMemEval |
| **O3** Calibrated reliability model | Develop a two-stage reliability model R(m, t) from five signal groups, trained and calibrated with user-level grouped cross-validation on HaluMem-derived validity labels. | Trained and calibrated model, signal ablation | AUROC, Brier and ECE reported on the 8 locked test users and on MemConflict, on all memories and on the user-sourced subset, against source-only and certainty-only models | RQ2 | HaluMem, MemConflict |
| **O4** Conflict detection and reliability-gated revision | Develop a staged conflict detector that distinguishes true updates, unreliable contradictions and condition-dependent values, and a revision policy gated by reliability and volatility; validate the detector on labelled conflict pairs. | Conflict detector, revision policy | Conflict detection accuracy and macro-F1 reported; revision accuracy with false and missed updates reported | RQ1, RQ3 | HaluMem, MemConflict, LoCoMo |
| **O5** Selective forgetting | Develop validity- and reliability-based forgetting that distinguishes superseding, archiving and deletion. | Forgetting lifecycle | Forgetting precision/recall and FAMA reported against no-forgetting and time-decay variants | RQ4 | Memora, MemoryAgentBench, HaluMem |
| **O6** Comparative evaluation | Evaluate the framework against seven baselines (including a REAL-style baseline built in the same pipeline) with ablations, significance tests and cost analysis. | Final evaluation report and paper | Hypotheses H1-H4 tested; all 16 metrics reported with 95% confidence intervals | RQ1-RQ5 | All seven |

## Mapping to the two main objectives

| Main objective | Objectives that deliver it | Measured by |
| --- | --- | --- |
| Conflict detection | O2 (schema, volatility, condition), O4 (detector) | Metric 4 (conflict detection accuracy), metric 5 (revision accuracy) |
| Hallucination rate | O3 (reliability), O4 (revision), O5 (forgetting), O6 (evaluation) | Metric 8 (hallucination rate) with subtype counts, metric 7 (factual accuracy) |

## Order of work

O1 comes first, because every later objective needs the harness and baseline numbers. O2 precedes O3 and O4, which share the schema. O5 builds on O3 and O4. O6 runs last, after the configuration is frozen. The timeline is in `08_Research_Methodology.md`, Section 16.
