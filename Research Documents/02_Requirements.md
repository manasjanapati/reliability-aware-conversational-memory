# Requirements

This file fixes what the project must deliver and how each requirement will be shown to be met. It has three parts: functional requirements from the research brief, the 16 evaluation metrics required by the course, and a traceability matrix linking each requirement to research questions, objectives, hypotheses, framework components, metrics and benchmarks.

**Main objectives of the problem statement:** conflict detection and hallucination rate. Conflict detection is fully measurable against labelled pairs; hallucination rate is anchored in benchmark ground truth at the question level and scored at the claim level by a validated judge (Section 2.4).

## 1. Functional requirements (from the research brief)

| ID | Requirement | What the framework must do | Component | Verified by |
| --- | --- | --- | --- | --- |
| F1 | Conflict detection | Find pairs of memories that cannot both hold and label the relation: duplicate, additional information, temporal succession (genuine update), contradiction, conditional coexistence, uncertain, unrelated; type conflicts as dynamic, static or conditional | Staged conflict detector (NLI filter, structured checks, LLM adjudicator) | Conflict detection accuracy on MemConflict and HaluMem update pairs |
| F2 | Temporal reasoning | Store when each fact holds (validity interval) separately from when it was recorded; answer current and historical questions at the right reference time | Bi-temporal schema, time-aware retrieval, query-time validity | Temporal ablation T1-T4; LongMemEval temporal and knowledge-update questions |
| F3 | Reliability assessment | Give each memory a calibrated score R(m, t) from source, certainty, corroboration, recency/volatility and contradiction signals | Two-stage reliability model with isotonic calibration | AUROC, Brier, ECE on held-out HaluMem users and MemConflict; compared with source-only and certainty-only models, on all memories and on the user-sourced subset |
| F4 | Memory revision | Decide merge, refine, supersede, dispute, mark unknown or keep both, based on reliability and attribute volatility, not recency alone | Reliability-gated revision policy | HaluMem update accuracy, update hallucination and omission rates |
| F5 | Selective forgetting | Retire memories from current use by validity and reliability; keep superseding, archiving and deletion distinct; never delete on low reliability alone | Forgetting lifecycle | Forgetting precision/recall, Memora FAMA |
| F6 | Hallucination reduction | Fewer answers with stale, false or unsupported claims, abstaining when no valid memory supports an answer | Whole read path (retrieval, premise check, evidence gating) | Hallucination rate with subtype counts |
| F7 | Efficiency | Interactive latency; measured write and read cost; behaviour as conversations grow | Cost logging in the evaluation harness | Latency, storage, overhead, scalability metrics |

### Non-functional requirements

| ID | Requirement | How it is met |
| --- | --- | --- |
| N1 | Reproducibility | Pinned model versions, temperature 0, cached LLM calls, recorded seeds, dataset manifest with SHA-256 checksums |
| N2 | No test leakage | All tuning on 12 HaluMem development users with user-grouped folds and 6 MemConflict development users; 8 HaluMem and 24 MemConflict test users and all test subsets used once, after a recorded freeze |
| N3 | Fair comparison | All systems share the answer LLM, embedding model, prompts and retrieved-context token budget; all models run locally (Methodology Section 14) |
| N4 | Licence compliance | Processed copies of HaluMem (CC BY-NC-ND 4.0) and MemConflict (no licence) are not redistributed |
| N5 | Auditability | Every memory record keeps its supporting turns, matching decision and change history |
| N6 | Honest reporting | Results per benchmark, never averaged across benchmarks; 95% confidence intervals; limitations stated |

## 2. The 16 required evaluation metrics

Status key: **Full** = computed against benchmark ground truth; **Anchored** = the benchmark supplies question-level ground truth (which questions probe which error type), but the per-answer decision is made by a validated LLM judge; **Proxy** = computed automatically and validated on a human-labelled sample; **Pilot** = no benchmark exists, measured in an exploratory user study.

### 2.1 Memory quality

| # | Metric | Definition and computation | Ground truth / benchmark | Status |
| --- | --- | --- | --- | --- |
| 1 | Memory retrieval precision | Gold evidence units among the top-K retrieved / K, at K = 5 and 10 | LoCoMo evidence turns, LongMemEval evidence sessions, HaluMem gold memory points (reported per benchmark) | Full |
| 2 | Memory retrieval recall | Gold evidence units retrieved in top-K / all gold units; NDCG@K also reported | Same as above | Full |
| 3 | Memory reliability score | Quality of R(m, t) as a predictor of validity: AUROC, Brier score, expected calibration error (ECE), precision and recall at the operating threshold; reported on all memories and on the user-sourced subset, where the source signal is constant | Validity labels derived from HaluMem gold memories, distractors and 3,122 update links (8 locked test users); transfer test on MemConflict | Full |
| 4 | Conflict detection accuracy | Accuracy, macro-F1 and per-type F1 on labelled memory pairs; MemConflict conflict-recognition and update-order scores | MemConflict static/conditional conflicts (Conflict_ID with Point_A/Point_B), dynamic updates (Updated_Attributes before/after), distractors (Others_Dynamic_Information); HaluMem 3,122 update links; MemoryAgentBench FactConsolidation | Full |
| 5 | Memory revision accuracy | HaluMem update accuracy; false updates (update hallucination) and missed updates (update omission) reported separately; LongMemEval knowledge-update accuracy | HaluMem memory-updating task; LongMemEval knowledge-update questions | Full |
| 6 | Selective forgetting precision | FP = \|D ∩ O\| / \|D\| and recall FR = \|D ∩ O\| / \|O\|, where D = records retired from current use and O = truly obsolete records; reported per operation (supersede, archive, delete); Memora FAMA as supporting metric | Obsolete records from HaluMem update links; Memora forgetting criteria | Full |

### 2.2 LLM performance

| # | Metric | Definition and computation | Ground truth / benchmark | Status |
| --- | --- | --- | --- | --- |
| 7 | Factual accuracy | Correct answers / answerable questions, judged by an LLM judge and checked with exact match / token F1; abstention rate reported separately | LoCoMo, LongMemEval, HaluMem QA | Full |
| 8 | Hallucination rate | HR = share of answers containing at least one stale, false or unsupported claim; claims extracted and verified against time-valid history by the local judge; counts per subtype reported; justified abstention is not a hallucination | Question-level subtype ground truth in Section 2.4; judge validated on 150 hand-labelled answers (Cohen's kappa at least 0.7 required) | Anchored |
| 9 | Contextual consistency | Share of answers that do not contradict the applicable (time-valid) conversation history, scored by the contradiction detector as in DECODE | LoCoMo, MemConflict; detector validated on a 100-answer human-labelled sample | Proxy |
| 10 | Personalization accuracy | Correct current-profile choices / personalization questions, by query type | PersonaMem (32K, 128K sample), LongMemEval single-session-preference | Full |
| 11 | Response coherence | 1-5 rubric (incoherent ... fully coherent) applied by an LLM judge from a different model family | Sampled responses; 100 responses rated by two humans; weighted kappa | Proxy |
| 12 | User satisfaction score | Mean 1-5 ratings (relevance to history, correctness of remembered facts, personalization, overall) | Real-user memory study (Methodology Section 12.4): 12-15 participants, 6 sessions each, ethics approval required | Pilot |

### 2.3 System performance

| # | Metric | Definition and computation | Benchmark | Status |
| --- | --- | --- | --- | --- |
| 13 | Retrieval latency | p50 and p95 search time per query, reported separately from generation time and end-to-end latency | All | Full |
| 14 | Memory storage efficiency | Records and bytes per 1,000 input tokens; compression ratio; tokens injected into the prompt per answer | All | Full |
| 15 | Computational overhead | LLM calls, input/output tokens, wall time and cost, separately for ingestion (write) and queries (read) | All | Full |
| 16 | Scalability with conversation length | Memory size, latency, cost and accuracy as history grows, with fixed model and hardware | MemoryAgentBench FactConsolidation 6K-262K tokens, PersonaMem 32K-128K, LongMemEval S (about 115K tokens) to M | Full |

**Summary:** 12 metrics fully measurable against ground truth, 1 benchmark-anchored and judge-scored metric (hallucination rate), 2 proxy metrics with human validation (contextual consistency, response coherence), 1 metric from the real-user study (user satisfaction). The real-user study also re-measures metrics 6-8 on real conversations. Every judge-scored or proxy metric has a human-agreement check.

### 2.4 Ground truth for the two main objectives

**Conflict detection** (labelled pairs, verified in the released files):

| Source | Pairs / items | Label |
| --- | --- | --- |
| MemConflict public release (30 users) | 2,946 dynamic, 360 static, 444 conditional conflict queries | Conflict type; static and conditional conflicts carry Conflict_ID with Point_A / Point_B roles; dynamic conflicts carry before/after values |
| HaluMem-Medium | 3,122 update links (new memory point -> the memory it replaces) | Temporal succession |
| HaluMem-Medium | 2,648 distractor (interference) memory points | Unconfirmed assistant content: not a valid update |
| Same users, sampled | Non-conflicting pairs | Negative class |

**Hallucination rate** (each subtype has question-level ground truth; the claim-level decision is made by the judge):

| Subtype | Source (count) |
| --- | --- |
| Unsupported claim | HaluMem Memory Boundary questions (828), LoCoMo adversarial questions (446), LongMemEval abstention questions (30) |
| False claim / false premise | HaluMem Memory Conflict questions (769), MemConflict static conflicts (360) |
| Stale claim | MemConflict dynamic conflicts (2,946), Memora forgetting-evidence criteria (396), HaluMem Dynamic Update questions (180) |
| Fabricated memory | HaluMem distractor memory points (2,648) |

### 2.5 Known limits of the data

- MemConflict questions have no evidence links, so retrieval precision and recall use LoCoMo, LongMemEval and HaluMem only.
- Memora questions are all current-state questions; historical validity is tested on HaluMem and MemConflict instead.
- STALE publishes generation scripts but no ready benchmark instances; it is optional.
- MemoryAgentBench FactConsolidation tells the model that newer facts win, so it tests recency resolution, not reliability.

## 3. Traceability matrix

| Requirement | Research question | Objective | Hypothesis | Framework component | Metrics (#) | Benchmarks |
| --- | --- | --- | --- | --- | --- | --- |
| F1 Conflict detection | RQ3 | O4 | H3 | Staged conflict detector | 4, 9 | MemConflict, HaluMem, FactConsolidation |
| F2 Temporal reasoning | RQ3 | O2, O4 | H3 | Bi-temporal schema, time-aware retrieval | 1, 2, 7 | LongMemEval, HaluMem, MemConflict |
| F3 Reliability assessment | RQ2 | O3 | H2 | Reliability model and calibration | 3 | HaluMem, MemConflict |
| F4 Memory revision | RQ1 | O4 | H1 | Reliability-gated revision | 5, 8 | HaluMem, LongMemEval, MemConflict |
| F5 Selective forgetting | RQ4 | O5 | H4 | Forgetting lifecycle | 6, 2 | Memora, HaluMem, MemoryAgentBench |
| F6 Hallucination reduction | RQ1 | O4, O6 | H1 | Read path and revision | 7, 8, 9, 11 | HaluMem, LoCoMo, LongMemEval, MemConflict |
| Personalization | RQ1, RQ4 | O6 | H1, H4 (no loss) | Whole framework | 10, 12 | PersonaMem, LongMemEval |
| F7 Efficiency | RQ5 | O6 | descriptive | Cost logging | 13-16 | All |
| N1-N6 | all | O1 | - | Evaluation harness, manifest | - | All |

The research questions, objectives and hypotheses are defined in `05_Research_Questions.md`, `06_Research_Objectives.md` and `07_Research_Hypotheses.md`; how each metric is produced is detailed in `08_Research_Methodology.md`, Section 12.
