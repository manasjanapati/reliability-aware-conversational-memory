# Research Questions

The research is guided by four core questions (RQ1-RQ4), each tested by a hypothesis, and one descriptive question (RQ5).

| RQ | Question | Gap | Main metrics | Main benchmarks |
| --- | --- | --- | --- | --- |
| RQ1 | **Hallucination reduction.** Does reliability-aware memory revision reduce memory-induced hallucination compared with recency-based revision and with no revision, without reducing factual accuracy? | G1, G3, G6 | Hallucination rate (with stale / false / unsupported counts), factual accuracy, revision accuracy, contextual consistency | HaluMem, LoCoMo, LongMemEval, MemConflict |
| RQ2 | **Reliability signals.** Which signals, namely statement source, linguistic certainty, corroboration, recency and attribute volatility, predict whether a stored memory is valid, does their combination add predictive value beyond statement source alone, and how well calibrated is it? | G2 | AUROC, Brier score, ECE, precision/recall at threshold | HaluMem (test users), MemConflict (transfer) |
| RQ3 | **Temporal reasoning and conflict detection.** Do validity intervals and time-aware retrieval improve conflict detection and temporal question answering over similarity-only retrieval? | G1, G3 | Conflict detection accuracy and macro-F1, temporal and knowledge-update accuracy, retrieval precision/recall | MemConflict, HaluMem, LongMemEval |
| RQ4 | **Selective forgetting.** Does validity-based selective forgetting reduce reliance on obsolete memories without degrading recall and personalization, compared with no forgetting and time-decay forgetting? | G4 | Forgetting precision/recall, FAMA, retrieval recall, personalization accuracy | Memora, HaluMem, PersonaMem |
| RQ5 | **Cost and scalability (descriptive).** What latency, token and storage overhead does the framework introduce, and how does it scale with conversation length? | G7 | Retrieval latency, storage efficiency, computational overhead, scalability | MemoryAgentBench, PersonaMem, LongMemEval |

## Why these questions

- **RQ1** carries the main objective of hallucination rate. It is framed against two comparators, recency-based revision (the dominant practice, gap G1) and no revision, and it carries a non-inferiority condition on factual accuracy, because a system can lower hallucination simply by abstaining more.
- **RQ3** carries the main objective of conflict detection, together with temporal reasoning, because a contradiction can only be classified as an update or a false statement once the time at which each value holds is known.
- **RQ2** isolates the novel part of the framework, the multi-signal reliability score, and asks whether it is both predictive and calibrated. Because the source signal alone almost separates HaluMem's distractors from user statements, RQ2 asks what the other signals add beyond source, and answers it on the user-sourced subset, where source cannot help.
- **RQ4** asks whether forgetting by validity beats forgetting by age, the approach of current systems (gap G4).
- **RQ5** is descriptive: it does not test a claim but documents the cost of the framework so that its benefit can be weighed against it.

Hypotheses for RQ1-RQ4 are in `07_Research_Hypotheses.md`.
