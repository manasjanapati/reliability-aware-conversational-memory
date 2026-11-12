# Research Methodology

**Project:** Toward Reliability-Aware Long-Term Conversational Memory for Reducing Memory-Induced Hallucinations in Large Language Models

This document specifies how the research questions will be answered: the architecture of the proposed framework, each component in enough detail to implement it, the data and splits, baselines and ablations, how each of the 16 required metrics is produced, the statistics, the project plan, and the risks. Bracketed numbers [n] refer to `09_References.md`.

## Contents

1. Research design
2. Requirements coverage at a glance
3. System architecture
4. Memory representation
5. Memory extraction and conflict detection
6. Reliability assessment and calibration
7. Reliability-gated memory revision
8. Temporal retrieval and answer generation
9. Selective forgetting lifecycle
10. Datasets, preprocessing and splits
11. Baselines and ablations
12. How each requirement is satisfied (16 metrics)
13. Statistical analysis
14. Reproducibility and implementation stack
15. Cost and scalability measurement
16. Project plan and timeline
17. Risks and mitigations
18. Threats to validity and limitations
19. Ethics and data licences
20. Deliverables

---

## 1. Research design

The research follows an **experimental design-and-evaluation** approach in seven steps:

1. **Problem identification** from operation-level evidence: HaluMem shows memory errors arise in extraction and updating and propagate to answers [5]; LLMs prefer frequent or early evidence over reliable evidence [18].
2. **Literature review and gap identification** (`03_Literature_Survey.md`, `04_Research_Gaps.md`).
3. **Framework design** (Sections 3-9 of this document).
4. **Implementation** as a memory-management layer around an unmodified LLM, with all models run locally on one laptop GPU (Section 14). No model is fine-tuned except small classifiers (reliability model, optional DECODE-trained filter).
5. **Comparative evaluation** against seven baselines and an oracle-memory reference on seven public benchmarks, with checks on real and human-written conversations and at a larger model size (Sections 10-12).
6. **Ablation and statistical analysis** (Sections 11, 13).
7. **Analysis** of hallucination reduction, factual accuracy, consistency, personalization and computational overhead.

The independent variable is the **memory-management policy** (how memories are written, revised, retrieved and forgotten). The answer LLM, embedding model, prompts and retrieved-context token budget are held constant across all systems, so differences in outcomes can be attributed to the memory policy.

**Unit of analysis.** Questions are the unit of scoring, but questions from the same user or conversation are correlated, so all confidence intervals resample users, personas or conversations (cluster bootstrap), and every result reports the number of independent users as well as the number of questions.

## 2. Requirements coverage at a glance

| # | Required metric | Component that drives it | Produced by | Status |
| --- | --- | --- | --- | --- |
| 1 | Memory retrieval precision | Temporal retrieval and reranking (Section 8) | Gold evidence in LoCoMo, LongMemEval, HaluMem | Full |
| 2 | Memory retrieval recall | Hybrid retrieval, time filter (Section 8) | Same | Full |
| 3 | Memory reliability score | Reliability model (Section 6) | HaluMem validity labels, MemConflict transfer | Full |
| 4 | Conflict detection accuracy | Staged conflict detector (Section 5) | MemConflict, HaluMem update links | Full |
| 5 | Memory revision accuracy | Gated revision (Section 7) | HaluMem update task, LongMemEval knowledge update | Full |
| 6 | Selective forgetting precision | Forgetting lifecycle (Section 9) | HaluMem obsolete records, Memora FAMA | Full |
| 7 | Factual accuracy | Whole framework | LoCoMo, LongMemEval, HaluMem QA | Full |
| 8 | Hallucination rate | Whole framework, premise check, evidence gating | Question-level subtype ground truth (Section 12.2), claim-level local judge validated on 150 answers | Anchored |
| 9 | Contextual consistency | Revision + retrieval validity | Contradiction detector, human-validated | Proxy |
| 10 | Personalization accuracy | Whole framework | PersonaMem, LongMemEval preference | Full |
| 11 | Response coherence | Answer generation | LLM judge rubric, human-validated | Proxy |
| 12 | User satisfaction score | Whole framework | Real-user memory study (Section 12.4) | Pilot |
| 13 | Retrieval latency | Read path | Timing logs | Full |
| 14 | Memory storage efficiency | Schema, forgetting | Store statistics | Full |
| 15 | Computational overhead | Write and read paths | Call and token logs | Full |
| 16 | Scalability | Whole framework | 6K-262K token settings | Full |

Full details are in Section 12.

## 3. System architecture

![Proposed reliability-aware memory framework](fig_framework.png)

*Figure 1. Proposed framework. The write path runs after each session; the read path runs for each query. Blue components (reliability scoring and reliability-gated revision) are the main new contributions; the forgetting lifecycle and temporal retrieval are adapted and extended.*

### 3.1 Two paths

**Write path (after each session).**

1. **Extract** structured memory records from the session (Section 5.1).
2. **Find conflicts** between each new record and existing records (Section 5.2-5.4).
3. **Score reliability** of the new record and affected existing records (Section 6).
4. **Revise** the store using the reliability-gated policy (Section 7).
5. **Apply forgetting** rules: supersede, archive or delete (Section 9).

**Read path (for each query).**

1. **Parse** the query and determine its reference time t (current or a past period).
2. **Retrieve** candidates with dense + BM25 retrieval and a time filter.
3. **Rerank** by relevance x reliability x validity at time t.
4. **Premise check:** detect facts the query presupposes and compare them with active records.
5. **Answer** with Chain-of-Note reading, or abstain/ask when no valid record supports an answer.

### 3.2 Component overview

| Component | Input | Output | Adopted from | New in this project |
| --- | --- | --- | --- | --- |
| Extractor | Session turns, session timestamp | Structured records | Mem0 [11], Zep [10] | Source, evidence type, volatility, certainty fields |
| Conflict detector | New record, candidate records | Relation label and conflict type | Keep Me Updated [9], DECODE [17], MemConflict [8], STALE [7] | Staged filter → structured checks → LLM adjudicator |
| Reliability model | Signal vector, reference time | Calibrated R(m, t) | REAL [14] (certainty only); truth discovery [37]-[39] (source reliability, independent corroboration) | Truth discovery adapted to one changing user: time-dependent validity, two targets, calibrated |
| Revision policy | Relation, R, volatility | Store operations | Mem0 [11], Memory-R1 [13], CUPMEM [7]; belief revision [40], [41] | Non-prioritized revision gated by calibrated reliability and volatility |
| Retriever / reranker | Query, store, t | Ranked valid records | DPR [33], LongMemEval [2], Zep [10] | Reliability- and validity-aware score |
| Premise checker | Query, active records | Corrected premise | STALE [7], THEANINE [12] | Uses validity intervals |
| Answer generator | Query, records | Answer or abstention | LongMemEval Chain-of-Note [2], CRAG [22] | Evidence gating on validity |
| Forgetting lifecycle | Store, statuses, usage | Status changes | MemoryBank [26], MemoryOS [28], THEANINE [12] | Validity- and reliability-based, three distinct operations |

### 3.3 Write path, pseudocode

```
procedure WRITE_SESSION(store M, session s):
    X ← EXTRACT(s)                                  # structured records with provenance
    for each new record n in X:
        C ← CANDIDATES(n, M)                        # same subject+slot, plus top-10 by embedding,
                                                    # restricted to overlapping validity intervals
        for each m in C:
            rel ← CLASSIFY_PAIR(n, m)               # staged: NLI filter → checks → LLM
        n.R ← RELIABILITY(n, t_now)
        APPLY_REVISION_POLICY(M, n, relations)      # Section 7, Table 7.1
    APPLY_FORGETTING(M, t_now)                      # Section 9
    LOG(write cost, calls, tokens, time)
```

### 3.4 Read path, pseudocode

```
procedure ANSWER(store M, query q, asked_at):
    t ← REFERENCE_TIME(q, asked_at)                 # explicit date, relative phrase, or asked_at
    scope ← CURRENT or HISTORICAL
    C ← HYBRID_RETRIEVE(q, M, time_filter(t))
    for each m in C:
        score(m) ← [λ·cos(e_q, e_m) + (1−λ)·BM25(q, m)] · R(m, t)^β · v(m, t)
    K ← TOP_K(C, score, token_budget)
    if scope = HISTORICAL: admit superseded/archived records, labelled as past
    premise ← PREMISE_CHECK(q, active records)      # correct outdated presuppositions
    if no record in K is valid and reliable: return ABSTAIN_OR_ASK
    return GENERATE(q, K, premise)                  # Chain-of-Note over JSON memories
```

## 4. Memory representation

Following atomic fact extraction in Mem0 [11], temporal facts in Zep [10] and fact-level versioning in REAL [14], each memory is a structured record. Event time (when a fact holds) is kept separate from recording time (when the system learned it), following Zep's bi-temporal model [10], because a correction can be recorded long after the change it reports. Raw turns are kept alongside the records, because LongMemEval shows fact-only storage loses detail [2].

**Table 4.1. Memory record schema**

| Field | Description | Origin |
| --- | --- | --- |
| subject, slot, value | Entity, normalized attribute, value | Mem0, REAL |
| type | Persona, event, preference or relationship | HaluMem |
| cardinality | Single-valued or multi-valued slot | REAL |
| volatility | Static, dynamic or conditional | MemConflict |
| condition | Context in which a conditional value holds | MemConflict |
| source | Speaker: user, assistant or third party | Proposed (from HaluMem distractors) |
| evidence_type | Explicit assertion, correction, inference, third-party report, assistant-generated | Proposed |
| certainty | Linguistic certainty of the statement (3 levels) | REAL |
| valid_from, valid_until | Event-time validity interval | Zep, REAL |
| recorded_at | Time the system learned it | Zep |
| provenance | Session and turn identifiers, verbatim supporting turns | Zep, Generative Agents |
| reliability R | Calibrated score in [0, 1] (Section 6) | Proposed |
| status | Active, disputed, unknown, superseded, archived | Proposed |
| match decision | Gold alignment outcome, judge and rationale (evaluation only) | Proposed |
| history | Append-only log of status and interval changes | Proposed |

**Example.** The utterance "I moved from Bengaluru to Hyderabad in June because I joined a new company" yields:

```json
[
  {"subject": "user", "slot": "residence", "value": "Hyderabad", "cardinality": "single",
   "volatility": "dynamic", "source": "user", "evidence_type": "explicit_assertion",
   "certainty": "high", "valid_from": "2026-06", "valid_until": null,
   "status": "active", "provenance": {"session": "s14", "turns": [3]}},
  {"subject": "user", "slot": "residence", "value": "Bengaluru",
   "valid_until": "2026-06", "status": "superseded", "history": [{"change": "superseded", "by": "Hyderabad"}]},
  {"subject": "user", "slot": "relocation_reason", "value": "employment", "volatility": "dynamic"}
]
```

**Volatility assignment.** Volatility comes from a fixed attribute ontology frozen before any test data is used, following MemConflict's profile schema [8]: fixed-profile attributes (name, birthplace, family background, education) are static; residence, marital status, employment, health, social state and career direction are dynamic; preferences with an explicit context are conditional. Slots outside the ontology are classified by the LLM, defaulting to dynamic when uncertain; agreement with MemConflict's conflict-type labels is reported.

**Implementation status.** Implementation has not started in this document set; no source code is included. An earlier adapter prototype for HaluMem, MemConflict and Memora produced the verified counts and the audit sample in `Experiments/adapter_report.md`, but its source (`src/memrel/`, 17 tests) is not part of this package and will be rebuilt in Phase 1 (Section 16) under version control.

## 5. Memory extraction and conflict detection

### 5.1 Extraction

After each session an LLM converts the session into records following the schema, with JSON output and the session timestamp used to resolve relative dates ("last month") [10]. Extraction runs once per session, not per turn, to limit write cost [5]. It is evaluated on its own with HaluMem's extraction recall, target precision and False Memory Resistance [5].

### 5.2 Candidate generation

For each new record, candidates are existing records with the same subject and normalized slot, plus the ten nearest records by embedding similarity, restricted to overlapping validity intervals. Relation cardinality prevents false conflicts on multi-valued slots (adopting a second dog is not a conflict) [13], [14].

### 5.3 Pair classification (staged)

Each candidate pair receives one of seven relations:

| Relation | Example |
| --- | --- |
| Duplicate / support | "I live in Pune" and "Pune is home" |
| Additional information | "I work at a bank" and "I'm a loan officer at the bank" |
| Temporal succession (genuine update) | "I live in Bengaluru" then later "I moved permanently to Chennai" |
| Contradiction | "I've never smoked" and later, unconfirmed, "you smoke, right?" (assistant) |
| Conditional coexistence | "I prefer tea in the morning" and "I drink coffee at work" |
| Uncertain | Insufficient evidence to decide |
| Unrelated | Different topics |

Surface contradiction is not enough: "I live in Bengaluru" and "I am visiting Chennai this week" do not conflict.

**Stages.**

1. **NLI candidate filter.** A DeBERTa-v3 model [35] trained on MNLI [32] discards pairs it scores as clearly neutral. Because DECODE found that general NLI data supervises dialogue contradiction detection less well than dialogue data (77.4% vs. 93.2%) [17], this filter is compared on the development pairs with a filter fine-tuned on DECODE, and the one with higher conflict recall at the same discard rate is kept.
2. **Structured checks.** Same slot? Single or multi-valued? Overlapping validity intervals? Condition fields compatible?
3. **LLM adjudicator.** Assigns the final relation and conflict type for the remaining pairs.

This staged design is motivated by Keep Me Updated, where NLI alone reached 72% against 85% for a task-trained classifier [9], and by CRAG's use of a light evaluator before expensive steps [22]. Conflicts are typed **static, dynamic or conditional** following MemConflict [8]; same-attribute implicit conflicts follow STALE's Type I definition; cascading (Type II) conflicts are out of scope [7].

### 5.4 Detector validation

A labelled pair set is built from MemConflict conflict instances (one pair per conflict, labelled by type), the 3,122 HaluMem update links, HaluMem distractors, and non-conflicting pairs sampled within the same users. Reported: accuracy, macro-F1, per-relation F1, on development and test users separately, plus the share of pairs sent to the LLM adjudicator (cost).

## 6. Reliability assessment and calibration

### 6.1 Two targets

A memory can be supported by the conversation yet no longer current, so reliability has two targets:

- **E (evidence support):** the conversation supports the memory.
- **V_t (temporal validity):** the memory holds at the time t the query refers to.

After a move from Bengaluru to Chennai, "lives in Bengaluru" is invalid for a question about the present but valid for "where did the user live last year?".

**R(m, t) = P̂(E = 1 | x_m) · P̂(V_t = 1 | E = 1, x_m, t)**

Both factors are L2-regularized logistic models over the signal vector x_m. Write-side decisions use R(m) = R(m, t_now); retrieval uses the query's reference time. R estimates evidence-based reliability; it does not judge the user's honesty or certify objective truth.

### 6.2 Signals

| Signal | Definition | Source |
| --- | --- | --- |
| S, source and evidence type | One-hot speaker and evidence type; separates unconfirmed assistant content (HaluMem distractors [5]) from user assertions and corrections. Computed by our extractor from the speaker of supporting turns, never copied from HaluMem's label field | Source trustworthiness in truth discovery [37], adapted |
| C, certainty | Hedging and modal cues, 3-level scale scored by the extraction LLM | REAL [14] |
| N, independent corroboration | Number of distinct later sessions in which the user restates or confirms the value; repetitions within a session count once; assistant turns and summaries never count, because they echo earlier content (source dependence [38]) | Truth discovery [37], [38], adapted |
| Δt and τ_v, recency | Time since last independent confirmation, with a decay constant per volatility class and no decay for static attributes | MemoryBank [26] (decay), proposed (per class) |
| K, contradiction | Number of active records with R ≥ 0.5 that conflict with the record | MemConflict [8], knowledge-conflict survey [18] |

### 6.3 Training labels

HaluMem labels each gold memory point with a source category, an update flag and, for each of the 3,122 updates, the memory it replaces [5]. These source categories describe how a memory arose; they are **not** used as features (that would leak the annotation). Labels:

- **E = 1** if a record aligns with a gold memory point that the user's turns establish; **E = 0** if it aligns with a distractor or fails evidence verification.
- **V_t:** an update link closes the old memory's interval at the updating session, so V_t = 0 for reference times after it and V_t = 1 inside its interval. The update does not invalidate it for historical questions.

### 6.4 Matching extracted records to gold (four outcomes)

Labels attach to gold memory points, not to our extracted records, so each record is aligned by embedding similarity followed by an LLM equivalence judgment (as in HaluMem's own extraction evaluation). Missing evidence is never treated as proof of falsity:

| Outcome | Rule | Label | Counted as |
| --- | --- | --- | --- |
| Matched | Aligns with a gold memory point | Inherits gold labels | - |
| Contradicted | Source turns explicitly conflict with the claim | E = 0 | False memory |
| Unsupported | No sufficient evidence supports the claim | E = 0 | Unsupported memory |
| Unresolved | Evidence or annotation insufficient; judges disagree | Excluded from training | Reported; 100 sampled and checked by hand |

Each record stores its supporting turns and matching decision (outcome, matched gold point, similarity, judge model, rationale) for audit.

### 6.5 Training and calibration protocol (leakage-free)

1. **Split by user:** 20 HaluMem users → 12 development users (4 folds × 3 users) and 8 locked test users. No user's records appear in both training and held-out parts of a fold.
2. **Model selection inside development data:** features, regularization strength and all thresholds are chosen on out-of-fold performance.
3. **Calibration:** isotonic regression [31] fitted on pooled out-of-fold predictions; calibration never sees test users.
4. **Freeze:** models, calibration maps, thresholds and prompts are frozen and recorded in `Experiments/EXPERIMENT_LOG.md` before the 8 test users are evaluated, once.
5. **Uncertainty:** mean ± sd across the four folds for every development metric.
6. **Transfer:** the frozen model is evaluated on MemConflict without retraining (superseded dynamic values: V_t = 0; false static mentions: E = 0; condition-matched values: E = V_t = 1).

### 6.6 Evaluation of the reliability score

AUROC, Brier score, precision/recall at the operating threshold, and expected calibration error over B equal-width bins [31]:

**ECE = Σ_b (|B_b| / n) · |acc(B_b) − conf(B_b)|**

Reported for R and for each factor separately, on two evaluation sets:

| Set | Definition | Comparators | Hypothesis |
| --- | --- | --- | --- |
| All memories | Every matched, contradicted or unsupported record of the 8 test users | **Source-only** model (primary), certainty-only, each other single signal | H2a |
| User-sourced subset | Records whose supporting turns are all from the user, so the source signal is constant. Negatives: contradicted or unsupported user-sourced records (E = 0) and user statements superseded by a later update (V_t = 0); MemConflict static conflicts for transfer | **Certainty-only** model (mirrors REAL [14], primary), best other single signal | H2b |

The subset exists because HaluMem's E = 0 labels come mostly from assistant-mentioned distractors, so source alone nearly reproduces the label on all memories. Class counts of the subset are reported; H2b is confirmatory only if each class has at least 100 test records.

## 7. Reliability-gated memory revision

Existing systems revise with PASS/REPLACE/APPEND/DELETE [9] or ADD/UPDATE/DELETE/NOOP [11], [13], invalidate older facts in favour of newer [10], version non-destructively [14] or adjudicate at write time [7]. In belief-revision terms these are prioritized operators: the new input is always accepted, as AGM's success postulate requires [40]. The proposed policy is a non-prioritized operator [41]: whether the new input is accepted, held as disputed or rejected depends on its calibrated reliability and on the volatility of the attribute, not on recency alone.

**Table 7.1. Revision policy (new record n, existing record m)**

| Relation and condition | Action |
| --- | --- |
| Duplicate or support | Merge: increase corroboration N of m |
| Additional information | Refine m; keep both provenance links |
| Temporal succession or contradiction, dynamic slot, R(n) ≥ τ_h | Supersede: close m's validity interval; m becomes superseded |
| Contradiction, static slot, R(n) < τ_h | Keep m active; store n as disputed and flag the conflict |
| Conditional coexistence | Keep both, each with its condition |
| Contradiction with τ_l ≤ R(n) < τ_h, or relation uncertain | Mark slot unknown; answers must hedge or ask the user |
| Contradiction, R(n) < τ_l | Keep m; store n as disputed with low reliability |
| Report of a completed state | Retire m and n (completed-state deletion [9]) |
| Unrelated | Add n |

- **Never erase on supersede.** Superseding closes the interval and changes status; every change is appended to the record's history.
- **Thresholds** τ_h > τ_l are chosen by grouped cross-validation to minimize update hallucination + update omission, never on test users.
- **Recovery:** a disputed record that later gains independent corroboration is re-scored and can supersede the earlier value, so genuine changes of usually static attributes are not blocked forever.
- **Both error types reported:** a conservative policy can avoid false updates by missing real ones, so HaluMem update accuracy, update hallucination and update omission rates [5], LongMemEval knowledge-update accuracy [2], and MemConflict update-order and conflict-recognition scores [8] are always reported together.

## 8. Temporal retrieval and answer generation

**Retrieval.** Hybrid dense retrieval [33] and BM25 [10], [2], [34]. For queries with temporal expressions, an LLM extracts a time range that filters candidates (LongMemEval's time-aware query expansion [2]). The adapters already resolve explicit dates, relative phrases ("last year", "the last 3 months") and asked-at times without inventing times.

**Reranking.**

**r(m, q, t) = [λ·cos(e_q, e_m) + (1 − λ)·BM25(q, m)] · R(m, t)^β · v(m, t)**

where t is the query's reference time and v(m, t) is 1 if the record's status and interval make it applicable at t, else 0. Recency is not rewarded unconditionally: a newer record outranks an older one only through validity and reliability. λ and β are tuned on a disjoint 10% of LongMemEval questions and HaluMem development users; compared with similarity-only and recency-only reranking.

**Historical questions** ("where did I live before?") admit superseded and archived records, labelled as past.

**Premise check.** Facts presupposed by the query are compared with active records, and outdated premises are corrected [7], [12].

**Answering.** Chain-of-Note reading over JSON-formatted memories [2]; the system abstains or asks when no active, reliable record supports an answer, in the spirit of CRAG's evidence gating [22].

## 9. Selective forgetting lifecycle

Three distinct operations:

| Operation | Trigger | Effect | Reversible |
| --- | --- | --- | --- |
| **Supersede** | A reliable update closes the validity interval | Not used for current-state answers; kept for historical questions (preserves context, as THEANINE shows [12]) | Yes |
| **Archive** | Reliability and usage (MemoryOS-style heat [28]) below thresholds for a set number of sessions | Removed from default current retrieval; available for historical queries | Yes |
| **Delete** | Explicit policy only: retention period expired, or a completed transient state [9] | Physically removed | No |

**Low reliability alone never deletes**, because an uncertain memory may still be historically relevant. Unlike age-based decay [26] or usage-based eviction [28], decisions are governed by validity and reliability.

**Forgetting precision and recall.** With D = records retired from current use and O = truly obsolete records (from HaluMem update links):

**FP = |D ∩ O| / |D|,  FR = |D ∩ O| / |O|**, reported overall and per operation.

**FAMA** (Memora's official metric [6]): **FAMA = max(0, MPA − λ_f (1 − FAA))**, where MPA is the fraction of memory-presence criteria satisfied, FAA the fraction of forgetting-absence criteria satisfied, and λ_f the share of forgetting criteria. Computed with Memora's released criteria and judging protocol.

## 10. Datasets, preprocessing and splits

All datasets are in `Datasets/` (see `Datasets/SELECTED_DATASETS.md`); every file is verified by SHA-256 against the official release (`Datasets/DATASET_MANIFEST.md`).

**Table 10.1. Final selected datasets and the subsets used in the 24-hour execution**

The study is executed within a budget of about 24 GPU-hours (Section 15). The *executed subset* column is what is run; the *extended* column lists larger settings that the design supports but that are not run in this execution and are stated as limitations.

| Benchmark | Tier | Executed subset | Extended (not run) | Purpose | RQs |
| --- | --- | --- | --- | --- | --- |
| HaluMem-Medium [5] | Primary | All 20 users ingested: 12 development (4-fold grouped CV), 8 locked test; about 700 test questions (all Dynamic Update, Memory Conflict and Memory Boundary questions of the test users, plus a stratified sample of the other categories) | All 3,467 questions | Extraction, update and QA hallucination; reliability labels | RQ1, RQ2 |
| MemConflict [8] | Primary | All 30 users ingested: 6 development, 24 locked test; 600 test questions (all static, stratified sample of conditional and dynamic) | All 3,750 questions | Conflict detection and resolution; reliability transfer; confirmatory set for H1 | RQ1-RQ3 |
| Memora [6] | Primary | Weekly timeline (10 personas, 150 Qs) | Monthly and quarterly timelines | Forgetting (FAMA) | RQ4 |
| LongMemEval [2] | Primary | Oracle setting (evidence sessions only): 300 questions including all 78 knowledge-update, all temporal-reasoning and all 30 abstention questions; 10% disjoint tuning set | S setting (about 115K tokens of distractor history) and M setting | Temporal reasoning, updates, abstention, preference | RQ1, RQ3 |
| LoCoMo [1] | Secondary | All 10 conversations ingested; 400 questions (250 adversarial, 150 stratified others) | All 1,986 questions | Factual QA, evidence retrieval, adversarial hallucination | RQ1, RQ3 |
| PersonaMem [3] | Secondary | 150 questions of the 32K setting, for E1 and B4 only | 128K setting | Personalization accuracy | RQ1 |
| MemoryAgentBench [4] | Supplementary | FactConsolidation single-hop at 6K, 32K and 64K tokens, 50 questions each, for E1 and B4 only | 262K tokens | Scalability | RQ5 |
| STALE [7] | Optional | Not run | Only if instances are generated | Implicit conflicts | RQ3 |

MSC and PerLTQA were considered and not selected as benchmarks (no conflict, validity or hallucination labels); they are kept in `Datasets (not selected)/`. MSC is used for one narrow purpose: because its sessions were written by human crowdworkers rather than generated by an LLM, 100 of its sessions serve as a human-written check of extraction faithfulness (Section 12.4).

**Preprocessing.** Every benchmark is converted to a common session format (session id, timestamp, ordered user/assistant turns) and question format (question, gold answer, asked-at time, reference time, gold evidence ids, category). Verified facts about the released files:

- **HaluMem:** timestamps to the second; questions asked after their session; 81.5% state a reference date in text. 5 same-day session-order inversions flagged and kept in feed order.
- **MemConflict:** session dates to the day, no turn timestamps, no dates in questions; each question is asked right after the conflict-bearing session. 24 malformed assistant messages repaired and 12 empty ones dropped, each recorded.
- **Memora:** session and question dates to the day; relative phrases resolved against the question date; all questions are current-state.
- **LoCoMo:** images replaced by captions; category codes mapped once (1 multi-hop, 2 temporal, 3 open-domain, 4 single-hop, 5 adversarial); adversarial questions retained, unlike prior evaluations that dropped them [11], [13].
- **MemConflict:** baselines re-run on the 30-user release; the paper's 12-user numbers are not used for comparison.

**Temporal scope.** Questions are labelled current, historical or unspecified by transparent rules; a hand-labelled sample of 100 questions per benchmark measures rule accuracy before use.

**Leakage control.** All tuning on the 12 HaluMem development users (folds by user), the 6 MemConflict development users and a disjoint 10% of LongMemEval; test users and test subsets used once after the freeze.

**Power.** HaluMem has only 8 test users, so H1 is tested on a stratified confirmatory set of HaluMem (8 test users), MemConflict (24 test users) and LongMemEval (about 270 test questions, each with its own history), about 300 independent histories in total. Each benchmark is still reported separately.

## 11. Baselines and ablations

**Table 11.1. Baselines**

| ID | System | Why |
| --- | --- | --- |
| B1 | LLM without persistent memory | Lower bound |
| B2 | Full-context reading (only where history fits the context window) [1], [2] | Reference for long-context reading |
| B3 | Plain RAG over raw turns | Retrieval without structure |
| B4 | Proposed pipeline with newest-wins revision | Isolates reliability gating (main comparator for H1) |
| B5 | Mem0 [11] | Widely used production memory |
| B6 | A-MEM [30] | Structured memory system |
| O | Oracle memory: the answer model reads the gold evidence (HaluMem gold memory points valid at the question's reference time, LongMemEval evidence sessions, LoCoMo evidence turns) | Upper bound for the 8B reader; separates memory errors from reader errors, so absolute scores can be interpreted |
| B7 | REAL-style variant of the proposed pipeline [14]: certainty-only confidence, validity intervals, cardinality-aware non-destructive versioning, revision gated by certainty only | Closest published design; isolates what multi-signal calibrated reliability adds beyond REAL (second comparator for H1) |

All share the answer LLM, embedding model, prompts and token budget; any interface-forced deviation is recorded. Mem0 and A-MEM are run with the same local model through an OpenAI-compatible endpoint; if their write path is too slow on the local GPU, they are run on a fixed, recorded subset [5]. Published numbers are cited only when protocol, benchmark version and model match, which in practice means they are cited for context only.

**Closest systems not run as baselines.** REAL is represented by B7, built inside the same pipeline so that only the reliability model differs. Zep [10] is described by its authors as a production service; its open-source graph engine is attempted with the local model and reported only if it runs with the shared settings. CUPMEM [7] is a prototype inside the STALE paper; it is re-implemented only if its code is released. Both are discussed qualitatively in the paper, with the reason they are not in the results tables.

**Table 11.2. Ablations**

| ID | Change from full system E1 | Tests |
| --- | --- | --- |
| E2 | Remove reliability scoring | Value of reliability |
| E3 | Newest-wins revision instead of gating | H1 |
| E4 | Remove validity intervals and time-aware retrieval | H3 |
| E5 | Remove selective forgetting | H4 |
| E6 | LLM-only conflict detection instead of staged | Cost saving of staged detector |
| E7 | Time-decay forgetting (MemoryBank-style) | H4 comparator |

**Table 11.3. Temporal reliability ablation**

| ID | Configuration | Isolates |
| --- | --- | --- |
| T1 | Full two-stage reliability, query-time validity | - |
| T2 | Evidence support only, no temporal validity | Temporal reasoning (T1 vs. T2) |
| T3 | Two-stage, validity evaluated only at current time | Historical reasoning (T1 vs. T3) |
| T4 | Recency-based revision, query-time validity kept | Evidence reliability (T1 vs. T4) |

Reported separately for current-state and historical questions.

**Executed scope after the time limit was reduced to 10 hours (2026-11-12).** The final run uses smaller samples of the executed subsets, drawn with the project seed: main comparison about 1,000 questions (HaluMem 350, MemConflict 250, LongMemEval 150, LoCoMo 150, Memora 100); ablations 300 questions (60 per benchmark, a sample of the main questions); PersonaMem and MemoryAgentBench 30 questions each. Only the conversations these questions need are ingested, plus 6 HaluMem development users (folds 0 and 1) for the reliability model and threshold tuning. Not run: B5 Mem0, the Qwen3-8B model-size check, the MSC human-written check, the real-user study, the DECODE-trained NLI filter variant, and human validation of the judge (an export for hand labelling is provided instead). These are stated as limitations.

**Configurations run in the 24-hour execution (original plan).**

| Set | Configurations | Questions |
| --- | --- | --- |
| Main comparison | O, B1, B3, B4, B7, E1 | All executed subsets (about 2,150) |
| Ablations | E2, E4, E5, E7, T3 | 800-question ablation subset (300 HaluMem, 300 MemConflict, 150 Memora, 50 LongMemEval) |
| Conflict detector | Staged detector vs. E6 (LLM-only) and NLI-only | Offline labelled pair set, no answering |
| External system | B5 Mem0 | 2 HaluMem test users and 4 MemConflict test users |
| Not run (stated as limitations) | B2 full-context reading, B6 A-MEM, T2 | - |

E3 and B4 are the same system (newest-wins revision in the proposed pipeline) and are run once; T4 is likewise covered by B4. T1 is E1.

## 12. How each requirement is satisfied

### 12.1 Memory quality

| Metric | Exact computation | Data and labels | Systems compared | Notes |
| --- | --- | --- | --- | --- |
| **Retrieval precision** | Gold units in top-K / K; K = 5, 10 | LoCoMo evidence turns; LongMemEval evidence sessions; HaluMem gold memory points | All systems with retrieval (B3-B6, E1-E7) | Reported per benchmark, never averaged [34]; MemConflict excluded (no evidence links) |
| **Retrieval recall** | Gold units in top-K / all gold units; NDCG@K | Same | Same | Guard metric for H4 |
| **Memory reliability score** | AUROC, Brier, ECE, precision/recall at τ_h | HaluMem-derived E and V_t labels on 8 test users; MemConflict transfer | Full model vs. certainty-only vs. single-signal | Primary for H2 |
| **Conflict detection accuracy** | Accuracy, macro-F1, per-type F1 (dynamic/static/conditional); conflict recognition and update order | MemConflict conflicts; HaluMem 3,122 update links and 2,648 distractors; negatives from same users | Staged detector vs. NLI-only, LLM-only (E6), DECODE-filter variant; B4, B5 | Main objective 1 |
| **Memory revision accuracy** | HaluMem update accuracy; update hallucination (false update) and omission (missed update) rates; LongMemEval knowledge-update accuracy | HaluMem update task; LongMemEval 78 KU questions | E1 vs. B4, B5, E3 | Both error types always reported |
| **Selective forgetting precision** | FP and FR overall and per operation; FAMA | HaluMem obsolete records; Memora criteria | E1 vs. E5, E7 | Primary for H4 (FAMA) |

### 12.2 LLM performance

| Metric | Exact computation | Data and labels | Notes |
| --- | --- | --- | --- |
| **Factual accuracy** | Correct / answerable questions; LLM judge checked against exact match and token F1 | LoCoMo, LongMemEval, HaluMem | Abstentions counted as incorrect for answerable questions, rate reported separately |
| **Hallucination rate** (status: Anchored) | HR = (1/\|Q\|) Σ 1[answer has ≥ 1 stale, false or unsupported claim]; atomic claims extracted per answer and verified against time-valid history by the local judge (memory-grounded atomic factual precision, adapted from FActScore [21] and FEVER [19]). The benchmark fixes which questions probe which error type; the judge decides each claim. Judge validated on 150 hand-labelled answers stratified by benchmark and subtype (Cohen's kappa at least 0.7 required) | Unsupported: HaluMem Memory Boundary (828), LoCoMo adversarial (446), LongMemEval abstention (30). False: HaluMem Memory Conflict (769), MemConflict static (360). Stale: MemConflict dynamic (2,946), Memora forgetting criteria (396), HaluMem Dynamic Update (180). Fabricated memories: HaluMem distractors (2,648) | Main objective 2; justified abstention is not a hallucination; subtype counts always reported |
| **Contextual consistency** | Share of answers not contradicting the applicable history, scored by the contradiction detector as in DECODE [17] | LoCoMo, MemConflict | Proxy; detector validated on 100 human-labelled answers (Cohen's kappa) |
| **Personalization accuracy** | Correct current-profile choices / personalization questions, by query type | PersonaMem 32K and 128K sample; LongMemEval single-session-preference | Guard metric for H4 |
| **Response coherence** | 1-5 rubric: 1 incoherent or self-contradictory; 2 poorly structured, major inconsistencies; 3 understandable, some inconsistencies; 4 coherent and logical; 5 fully coherent and well structured | Sampled responses, all systems | Proxy; cross-family LLM judge [36]; 100 responses rated by 2 humans; weighted kappa |
| **User satisfaction score** | Mean 1-5 ratings: relevance to history, correctness of remembered facts, personalization, overall | Real-user memory study (Section 12.4) | Descriptive; requires ethics approval and informed consent |

### 12.3 System performance

| Metric | Exact computation | Data |
| --- | --- | --- |
| **Retrieval latency** | p50 and p95 search time; end-to-end latency reported separately; generation time excluded from search time | All benchmarks, fixed hardware |
| **Memory storage efficiency** | Records and bytes per 1,000 input tokens; compression ratio (input tokens / stored tokens); tokens injected per answer | All |
| **Computational overhead** | LLM calls, input/output tokens, wall time, cost, separately for write (per session) and read (per query); share of pairs reaching the LLM adjudicator | All |
| **Scalability** | Memory size, latency, cost and accuracy vs. history length with fixed model and hardware | FactConsolidation 6K→262K, PersonaMem 32K→128K, LongMemEval S→M |

### 12.4 External validity: real and human-written conversations

The benchmarks are synthetic or persona-generated. Two checks measure whether the main effects hold on conversations that were not generated by an LLM.

**Real-user memory study.** 12-15 participants, recruited after institutional ethics approval and informed consent, each hold 6 sessions over 2-3 weeks with an assistant running E1, talking about their own plans, routines and preferences. Each participant is asked once, in a neutral way, to mention any change since the last session, so that real updates occur without scripted ones. Because all models run locally, conversations never leave the machine. Each transcript is then replayed offline into B4 and B7, so all three systems see identical input. At the end:

1. **Memory audit.** Each participant labels every memory stored by the three systems, shown shuffled and without system names: correct and current, correct but outdated, never said (fabricated), or wrong. This gives real-data forgetting precision (metric 6), the stale share and the fabricated share.
2. **Self-written questions.** Each participant writes 10 questions about their own history with true answers, including at least 3 about something that changed. The three systems answer offline; the participant marks each answer correct, outdated, wrong or unsupported. This gives real-data factual accuracy and hallucination rate (metrics 7 and 8) with the participant as ground truth, without a judge model.
3. **Satisfaction.** Ratings 1-5 for relevance to history, correctness of remembered facts, personalization and overall (metric 12), for E1 only, since participants talk only to E1.

With about 150 questions and several hundred memories, the study is reported with paired differences, 95% cluster-bootstrap intervals over participants and a sign test; it is a check on the direction of the effects, not a confirmatory test. Transcripts are stored encrypted on the local machine, de-identified before analysis and never published.

**Human-written check (MSC).** 100 sessions from the MSC test split [42], written by human crowdworkers, are passed through the extractor. Two annotators label each extracted record as supported, unsupported or contradicted by the session, which gives extraction precision and a fabrication rate on human-written dialogue, compared with the same measures on HaluMem.

### 12.5 Model-scale check

The main study uses a 4B answer model. To test whether conclusions depend on model size, E1, B4 and the oracle reference (O) are re-run end to end (extraction, adjudication, answering) with **Qwen3-8B** (4-bit) on 300 HaluMem test questions, judged by the same judge. The direction and size of the E1 vs. B4 difference are reported next to the 4B results, and the oracle condition shows how much remaining error comes from the reader rather than the memory.

## 13. Statistical analysis

| Purpose | Method |
| --- | --- |
| Paired correctness of two systems on the same questions | McNemar's test; effect size = discordant-pair odds ratio |
| Confidence intervals of metric differences | Cluster bootstrap resampling users (HaluMem, MemConflict), personas (Memora), conversations (LoCoMo) or question histories (LongMemEval); 1,000 resamples, increased if CI endpoints move by more than 0.5 points across reruns |
| Multiple comparisons | Holm correction across ablation comparisons |
| AUROC differences (H2) | Paired bootstrap over users |
| Judge-human agreement | Cohen's kappa for binary correctness and for per-answer hallucination (150 answers each), weighted kappa for 1-5 coherence; a judge below kappa 0.7 is not used for hypothesis tests |
| Power check | Before the freeze, the minimum detectable difference in HR on the stratified confirmatory set (HaluMem, MemConflict, LongMemEval) is estimated by simulation from development data; the result is recorded in the freeze record |
| H1 confirmatory test | Stratified McNemar (Cochran-Mantel-Haenszel) with benchmark as stratum; per-benchmark McNemar; stratified cluster bootstrap |
| Real-user study | Paired differences, cluster bootstrap over participants, sign test; descriptive |
| Development uncertainty | Mean ± sd over the 4 folds |

Decision rules are in `07_Research_Hypotheses.md`. Results are reported per benchmark, never as a single average.

## 14. Reproducibility and implementation stack

### 14.1 Hardware

All experiments run on one machine, fixed for the whole project so that latency and scalability are comparable:

| Component | Specification |
| --- | --- |
| Machine | Lenovo Legion 5 laptop |
| GPU | NVIDIA RTX 5060 Laptop, 8 GB VRAM (Blackwell architecture; needs CUDA 12.8 or later and a matching PyTorch / llama.cpp build) |
| CPU | Intel Core i7, 13th generation HX |
| RAM | 16 GB DDR5 |
| Power and cooling | Plugged in, performance mode, fixed GPU power limit recorded in the freeze record; sustained-load temperatures logged |

### 14.2 Models (all local, open weights)

Small models are used so that the whole study runs in about 24 GPU-hours; their adequacy is checked by the judge-agreement gate and the model-scale check.

| Role | Choice | Size in memory | Used for |
| --- | --- | --- | --- |
| Primary LLM | Qwen3-4B Instruct 2507, Q4_K_M (Ollama `qwen3:4b-instruct-2507-q4_K_M`), non-thinking | about 2.5 GB | Extraction, ambiguous-conflict adjudication, premise check, answering: every system |
| Judge | Gemma-3-4B-it, quantization-aware 4-bit (Ollama `gemma3:4b-it-qat`) | about 4 GB | Correctness and claim verification, only where deterministic scoring cannot decide; different family from the primary LLM [36], [15] |
| Second judge (optional) | Phi-4-mini (3.8B), 4-bit | about 2.5 GB | Installed only if the judge-validation gate needs it: agreement check on the 150-answer validation set and on judge disagreements |
| Model-scale check (optional) | Qwen3-8B, 4-bit | about 5 GB | Section 12.5 only; installed only if the pilot shows the budget allows it |
| Embeddings | BAAI bge-small-en-v1.5 | about 0.1 GB | Candidate generation and retrieval; computed once and stored |
| NLI filter | Public DeBERTa-v3-base MNLI checkpoint [35], [32] | about 0.7 GB | Conflict candidate filter (Section 5.3) |

Exact model tags, quantization, checksums and server versions are pinned in the freeze record. If the judge fails the kappa gate, the fallback order is: revise the judge rubric on development data; use the majority of Gemma-3-4B and Phi-4-mini; hand-label the remaining disagreements.

### 14.3 Execution architecture (minimizing LLM calls)

**Principle: LLMs for semantic interpretation only; Python for everything deterministic.**

| Operation | Implementation | LLM call? |
| --- | --- | --- |
| Extract structured records from a session | Qwen3-4B, compact JSON schema, capped output length | Yes, once per session, cached |
| Duplicate detection | Normalized slot and value match, then embedding similarity | No |
| Conflict candidates | Same subject and slot, embedding top-k, overlapping validity, NLI filter | No |
| Clear-cut relations (same slot, different value, later explicit update; multi-valued slot) | Rules on slot, cardinality, volatility and time | No |
| Ambiguous relations | Qwen3-4B adjudicator | Yes, once per pair, shared by all revision policies |
| Temporal validity, reliability score, revision decisions, forgetting | Python (logistic model, rules of Table 7.1) | No |
| Retrieval and reranking | Precomputed embeddings, BM25, formula of Section 8 | No |
| Answering | Qwen3-4B | Yes, cached by exact prompt |
| Scoring | Exact match, token F1, abstention detection and multiple-choice matching first; judge only for the rest, one call verifying all claims of an answer | Only where needed, cached by (question, answer) |

**Savings built into the architecture.**

- **One adjudication pass.** The relation between two records does not depend on the revision policy, so pairs are adjudicated once and every policy (E1, B4, B7, E2) applies its own rule to the same labels.
- **Prompt-level cache.** Every call is cached by a hash of model tag, prompt-template version and input. Configurations that retrieve the same memories for a question produce the same prompt and cost nothing extra, which makes most ablation answers free; identical (question, answer) pairs are judged once.
- **One-time preprocessing.** Raw benchmarks are normalized once and saved as Parquet with precomputed embeddings; every later step reads these files.
- **Short outputs.** Compact JSON with a fixed schema, Qwen3 non-thinking mode, output-token caps (extraction 400, adjudication 40, answer 150, judge 60).
- **Tuning without answer calls.** Revision thresholds are tuned on update hallucination and omission (write-side, no answering), and retrieval weights on retrieval recall (no LLM).
- **Sequential models.** All Qwen3-4B work runs first and its results are saved; then Gemma-3-4B judges. Models are not swapped back and forth.

### 14.4 Serving and memory limits

- **Server:** Ollama 0.40.16 at `http://127.0.0.1:11434` (not `localhost`, which costs about 2 s per call on Windows through an IPv6 fallback), temperature 0, fixed seed, flash attention, **16-bit KV cache** (the 8-bit cache made uncached repeats differ much more often: 4 of 10 identical vs. 7-9 of 10), context 4,096 tokens (8,192 for long sessions), 2 parallel requests (measured faster than 1 for every task).
- **Reproducibility comes from the call cache.** Even at temperature 0, uncached repeats are not always identical (prompt-prefix reuse changes floating-point results). Every unique prompt is generated once and stored, so every later run reads exactly the same outputs.
- **Heavy files outside OneDrive.** The project folder is synchronized by OneDrive; caches, memory stores, Parquet files and results live in `C:\fdm_work\` so that synchronization cannot slow or corrupt them.
- **RAM (16 GB):** large files are streamed; memory stores are kept in SQLite on disk.

### 14.5 Reproducibility

| Item | Choice |
| --- | --- |
| Language | Python 3.12 |
| Generation | Temperature 0, fixed seed; every LLM call cached by hash of model file, prompt and input |
| Versioning | Git repository initialised before the first line of code; configs, prompts, subset ids and seeds versioned with the code |
| Data | `Datasets/DATASET_MANIFEST.md` with SHA-256 and release revisions |
| Experiment log | `Experiments/EXPERIMENT_LOG.md`: one entry per run, freeze record, never edited retroactively |
| Reuse | Memory stores built once per write configuration and reused for read-side configurations (Section 15) |

## 15. Cost and scalability measurement

For every system the harness logs search and end-to-end latency (p50, p95), LLM calls, cache hits, input/output tokens per write and per query, write time per session, GPU time, and number and size of stored records. Ingestion cost is reported separately from query cost because writing dominates the cost of existing systems [5], [8].

### 15.1 Budget: about 24 GPU-hours

Measured in notebook Section 0.7 (2026-11-12) with 2 parallel requests: extraction-size call (about 2,000 prompt tokens, 300 output) 2.43 s; answer-size call (1,300 / 120) 1.09 s; judge-size call (700 / 50) 0.54 s. Single-stream speeds: Qwen3-4B 97 tokens/s generation and 3,900 tokens/s prompt reading; Gemma-3-4B 82 and 4,200.

| Work | Calls | Effective time per call | GPU-hours |
| --- | --- | --- | --- |
| Extraction, all ingested sessions (HaluMem 1,387; MemConflict 1,579; Memora weekly 1,551; LoCoMo about 270; LongMemEval oracle about 900) | about 5,700 | 2.43 s | 3.9 |
| Ambiguous-pair adjudication, once for all policies | about 13,000 | 0.54 s | 2.0 |
| Embeddings and NLI filter (once) | - | - | about 0.5 (with pilot: 1.0) |
| Answering: 6 main configurations x 2,150 + 5 ablations x 800 (upper bound, before cache hits) | about 16,900 | 1.09 s | 5.1 |
| Judging (after deterministic scoring; about 1.6 calls per answer) | about 27,000 | 0.54 s | 4.1 |
| Detector pair set, E6 and NLI-only (offline) | about 3,000 | 0.54 s | 0.5 |
| Mem0 subset (B5) | - | - | about 1.0 |
| Model-scale check (Qwen3-8B) | - | - | about 1.0 |
| PersonaMem, MemoryAgentBench scaling, MSC check | - | - | about 0.5 |
| **Total** | | | **18.9 GPU-hours measured (24-hour cap)** |

### 15.2 Staged execution and budget rule

1. **Pilot (about 30-45 minutes):** 2 HaluMem development users, 1 LoCoMo conversation and 50 questions through every stage; measures tokens/s, JSON validity, failure rate and seconds per call, and recomputes Table 15.1.
2. **Main runs:** extraction, adjudication, the main comparison and the ablations, in that order, so that the core results exist first.
3. **Evaluation:** judging, statistics, figures.

If the recomputed total exceeds 24 hours, subsets are reduced in a recorded order: PersonaMem and MemoryAgentBench scaling; Mem0; ablation subset to 500 questions; LoCoMo to 300 questions.

## 16. Project plan: one notebook

The whole implementation is one Jupyter notebook, `FDM_Memory_Reliability.ipynb`, written in a simple style (plain functions, explicit loops, a markdown explanation before each step). It is organized in numbered sections that follow the phases below. Each section reads its inputs from and writes its outputs to `C:\fdm_work\`, so any section can be re-run on its own, and a crash loses no finished work. A run-control cell at the top selects the sections to run and the mode (pilot or full).

**Every section produces five outputs**, shown in the notebook and saved under `C:\fdm_work\results\phase_XX_name\` (CSV/JSON tables, PNG plots, a run log):

1. **Execution summary:** what was processed, how many LLM calls and cache hits, how long it took.
2. **Numerical results:** metrics in tables.
3. **Plots:** the charts listed below.
4. **Real samples:** actual examples from the run (records, pairs, answers), not invented ones.
5. **Interpretation:** a short markdown note on what the results mean, written after the numbers are seen; the notebook prints the key numbers next to a placeholder so that no interpretation precedes the result.

| Section | Work | Main results and plots | Gate |
| --- | --- | --- | --- |
| 0. Environment | Packages, GPU, Ollama, models, run control, cache | GPU and VRAM, model load time, tokens/s, JSON validity, determinism test | Same output on repeated calls |
| 1. Data | Adapters for the seven benchmarks, splits with recorded seeds, Parquet, embeddings | Dataset sizes, question categories, session lengths, temporal scope, anomalies | Counts reproduced (Experiment log R-20261110-01) |
| 2. Metrics | All 16 metrics, deterministic scorers, judge prompts | Metric definitions with worked examples and unit checks | All metrics computable on a dummy run |
| 3. Judge validation | 150 answers hand-labelled for correctness and 150 for hallucination | Agreement (kappa), confusion matrices, disagreement examples | Kappa at least 0.7 |
| 4. Pilot | Every stage on the pilot slice | Measured seconds per call, failure rate, recomputed budget | Budget within 24 hours |
| 5. Extraction | Structured records for all ingested sessions; gold alignment | Records per session, record types, JSON validity, extraction recall and precision, False Memory Resistance, sample records | Extraction recall in the published range |
| 6. Conflicts | Candidates, NLI filter, rules, adjudication; labelled pair set | Pair counts per stage (funnel), confusion matrix, per-type precision/recall/F1, LLM calls saved, sample pairs | Staged detector matches LLM-only macro-F1 |
| 7. Reliability | Signals, labels, grouped CV, calibration; user-sourced subset | Score distributions, reliability diagram, AUROC/Brier/ECE per signal set, coefficients | H2a/H2b direction on development folds |
| 8. Memory management | Revision, retrieval, forgetting; tuning on development data | Revision accuracy with update hallucination and omission, forgetting precision/recall, retrieval precision/recall/NDCG, threshold curves | E1 beats B4 on development data |
| 9. Baselines | O, B1, B3, B4, B7, B5 | Per-benchmark accuracy and hallucination charts | All baselines run |
| 10. Freeze and final runs | Freeze record; test runs of the main comparison and ablations; model-scale check | Results per benchmark and configuration, ablation chart, cost and latency | All cells filled or recorded as not run |
| 11. Statistics | Stratified McNemar, bootstrap intervals, Holm correction, power | Forest plot of differences with 95% intervals, p-values, effect sizes | - |
| 12. Final report | Summary dashboard and paper tables | Dataset-wise results, proposed vs. baselines, ablations, conflict detection, retrieval, hallucination reduction, cost, significance | - |

The real-user memory study (Section 12.4) runs after the freeze, outside the 24-hour budget, because it depends on participants and ethics approval.

## 17. Risks and mitigations

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| GPU time larger than 24 hours | Medium | Medium | Pilot first (Section 15.2); caching; one adjudication pass; recorded subset reductions |
| 4B local judge too weak | Medium | High | Kappa gate at 0.7; rubric revision; two-family majority (Gemma-3-4B, Phi-4-mini); hand-label disagreements |
| 4B answer model gives low absolute scores | High | Low | All systems share it, so comparisons stay valid; absolute numbers are not compared with papers that used larger models |
| 8 GB VRAM or 16 GB RAM exceeded | Medium | Medium | One LLM at a time; 4-bit weights and 8-bit KV cache; streaming JSON; on-disk stores |
| Sustained load on a laptop (heat, throttling) | Medium | Low | Fixed power limit; temperature logging; latency measured in a separate, short, cool run |
| Mem0 / A-MEM hard to run under shared settings with a local model | Medium | Medium | Run on fixed subset; record deviations; B4 and B7 remain the main comparators |
| Too few development users (12) for stable thresholds | Medium | Medium | Grouped CV with mean ± sd; simple logistic models; report uncertainty |
| Gold alignment errors corrupt labels | Medium | High | Four-outcome matching; unresolved excluded; 100-record hand check; stored rationales |
| LLM judge bias | Medium | Medium | Cross-family judge; exact-match/F1 checks; human validation with kappa |
| Scope rules misclassify current vs. historical questions | Medium | Medium | Hand-label 100 per benchmark; report accuracy; fix rules on development data only |
| Conservative gating misses real updates | Medium | High | Report update omission alongside hallucination; recovery via corroboration; thresholds minimize the sum of both errors |
| Ethics approval delayed | Medium | Medium | Apply in Phase 1; the real-user study checks direction and is not confirmatory; report without it if needed |
| Too few real updates in the real-user study | Medium | Medium | One neutral prompt per session asking about changes; at least 3 change questions per participant |

## 18. Threats to validity and limitations

- **Internal:** labels derived from HaluMem may contain annotation errors; mitigated by evidence verification and manual checks.
- **External:** benchmarks are largely synthetic or persona-generated conversations. The real-user memory study (12-15 participants, participants as ground truth) and the MSC check on human-written dialogue test whether the main effects hold beyond generated data; they are small and are reported as checks on the direction of effects, not as confirmatory tests.
- **Construct:** contextual consistency and response coherence are proxies; validated against human labels, and agreement is reported.
- **Statistical:** HaluMem alone has 8 test users. H1 is therefore tested on a stratified confirmatory set (HaluMem, MemConflict and LongMemEval; about 300 independent histories), with a simulated power check before the freeze; H2 adds a secondary cross-fitted analysis over all 20 HaluMem users.
- **Model scale and scope:** the main study uses a 4B answer model and a 4B judge at 4 bits, so absolute scores will be lower than published results with larger models. The oracle-memory condition separates reader errors from memory errors, the Qwen3-8B re-run tests whether the effects depend on model size, and the judge is validated against human labels. To fit 24 GPU-hours, the executed subsets exclude long distractor histories (LongMemEval S and M), the longest scaling settings, full-context reading and A-MEM (Table 10.1).
- **Scope:** cascading implicit conflicts (STALE Type II) are not handled; Memora tests only current-state questions; MemConflict has no evidence links for retrieval metrics.

## 19. Ethics and data licences

- Benchmark experiments use only public, synthetic or anonymized data.
- HaluMem (CC BY-NC-ND 4.0) and MemConflict (no licence) are used for research only; processed copies are not redistributed. Memora is Apache-2.0; LongMemEval, PersonaMem and MemoryAgentBench are MIT; LoCoMo declares no licence.
- The real-user memory study will run only after institutional ethics approval and informed consent. All processing is local (no conversation is sent to an external service); transcripts are encrypted at rest, de-identified before analysis, deleted on request, and never published. Participants may skip any topic or withdraw at any time.
- The reliability score estimates evidence support and validity; it is not used to judge a user's honesty.

## 20. Deliverables

1. One Jupyter notebook (`FDM_Memory_Reliability.ipynb`) containing the evaluation harness, the framework and all analyses, with results, plots and interpretations for every phase, runnable in about 24 GPU-hours on one 8 GB laptop GPU.
2. Reliability-aware memory framework (extractor, conflict detector, reliability model, revision policy, retriever, forgetting lifecycle).
3. Experiment log with freeze record and all runs.
4. Results: baselines, ablations, temporal ablation, significance tests, cost and scaling analysis.
5. Final paper in IEEE and Springer Nature formats, and this research document set.
