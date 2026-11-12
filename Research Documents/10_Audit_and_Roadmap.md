# Audit and Roadmap

**Project:** Toward Reliability-Aware Long-Term Conversational Memory for Reducing Memory-Induced Hallucinations in Large Language Models

**Audit date:** 2026-11-12. **Scope:** documents 01-09, `Experiments/`, `Datasets/`, `References/` and the paper drafts in `Paper/`. **Revised:** 2026-11-12 (twice): first after the design fixes in Section 3, then after the reference check and the fixes for the residual limitations in Section 1.2.

This document records an independent audit of the research design, how each issue was resolved, the resulting score, and whether the work is feasible and publishable. The implementation plan itself is in `08_Research_Methodology.md`, Sections 14-16. Bracketed numbers [n] refer to `09_References.md`.

## 1. Scores

| Stage | Score | Basis |
| --- | --- | --- |
| At audit | 76/100 | Scored as a finished-project plan with a 16-week deadline |
| Clarified scope | 79/100 | Code is not part of the package, and there is no deadline: points for missing code, timeline and git restored |
| After design fixes | about 91/100 | All design issues in Section 3 resolved in the documents and the paper |
| After reference check and limitation fixes | about 95/100 | References [37]-[42] verified; power, external validity and model scale addressed in the design (Section 1.2) |
| 24-hour execution plan (current) | **about 89/100** | Executed with Qwen3-4B and a 4B judge in about 24 GPU-hours, one notebook; long distractor histories, the longest scaling settings, B2, B6 and T2 are not run (Section 1.4) |

### 1.1 Breakdown

| Area | At audit | After fixes | What changed |
| --- | --- | --- | --- |
| Problem and motivation | 9/10 | 9/10 | Unchanged; already strong |
| Literature and references | 13/15 | 14/15 | Truth discovery and belief revision added ([37]-[41]) |
| Research gaps | 11/15 | 14/15 | G2 restated against truth discovery; G1 linked to non-prioritized revision |
| Research questions, objectives, hypotheses | 12/15 | 14/15 | H2 split into H2a (vs. source-only) and H2b (user-sourced subset); RQ2, O3, O6 updated |
| Methodology | 17/25 | 22/25 | H2 evaluation sets; hallucination rate marked "Anchored" with a kappa gate; B7 REAL-style baseline; power check |
| Feasibility and plan | 6/10 | 9/10 | Local compute stack, GPU-hour estimate, pilot rule, gated plan without a deadline |
| Reproducibility and ethics | 8/10 | 9/10 | Code status corrected; git required in Phase 0; models and hardware pinned |
| **Total** | **76** | **91** | |

### 1.2 Residual limitations and how the design now addresses them

| Limitation (was -9 points) | Fix | Points recovered | Where |
| --- | --- | --- | --- |
| References [37]-[41] unchecked | All five checked against Crossref; [37]-[39] PDFs downloaded from author pages and arXiv and read; [40], [41] paywalled (no legal free copy). Reading [39] showed truth discovery has variants for evolving truths, so G2 was reworded to rest on single-source conversational memory, query-time validity and calibration | +1 | `09`, `03`, `04`, `References/` |
| 8 HaluMem test users limit power | MemConflict split into 6 development and 24 test users; H1 tested on a stratified confirmatory set (HaluMem + MemConflict + LongMemEval, more than 200 independent histories) with a Cochran-Mantel-Haenszel test and a consistency-of-direction rule; H2 adds a cross-fitted analysis over all 20 HaluMem users | +1.5 | `02`, `07`, `08` Sections 10, 13, paper |
| Synthetic benchmark conversations | Real-user memory study (12-15 participants, 6 sessions, transcripts replayed into E1, B4, B7, participants as ground truth for stored memories and self-written questions); MSC check of extraction on human-written dialogue ([42]) | +1 | `01`, `02`, `07`, `08` Section 12.4, paper |
| 4-8B models lower absolute scores | Oracle-memory reference (O) separates reader errors from memory errors; end-to-end re-run of E1, B4 and O with Qwen3-8B on 300 HaluMem test questions | +0.5 | `07`, `08` Sections 11, 12.5, 15, paper |

### 1.3 What still costs points (about 5)

- **Real-user evidence is small.** 12-15 participants check the direction of effects; they cannot confirm them. The study also depends on ethics approval.
- **Model scale is checked only from 4B to 8B.** Behaviour with frontier-size models is not tested on this hardware.
- **The main evidence is still synthetic.** The stratified confirmatory set uses benchmark data; real-data checks support it but do not replace it.
- **Benchmark labels.** HaluMem-derived validity labels may contain annotation errors (mitigated by four-outcome matching and hand checks).
- **[40] and [41] were not read in full** because they are paywalled; only their bibliographic records were verified, and the claims made about them are their standard, widely cited content.

### 1.4 The 24-hour execution plan (2026-11-12)

At the author's request the study is executed within about 24 GPU-hours, with smaller models and one notebook:

- **Models:** Qwen3-4B (primary), Gemma-3-4B (judge), Phi-4-mini (agreement check), Qwen3-8B (model-scale check only).
- **Architecture:** LLM calls only for semantic steps (extraction, ambiguous conflicts, answering, judging what deterministic scoring cannot decide); one adjudication pass shared by all policies; prompt-level caching; one-time preprocessing; short JSON outputs.
- **Scope:** main comparison (O, B1, B3, B4, B7, E1) on about 2,150 questions; ablations on 800; LongMemEval in the oracle setting; PersonaMem and MemoryAgentBench reduced; B2, B6 and T2 not run.
- **Notebook:** one notebook with a results summary, tables, plots, real samples and an interpretation for every phase.

**Effect on the score (about -6):** without LongMemEval S/M the study no longer tests retrieval under long distractor histories (-2), scalability stops at 64K tokens (-1), fewer baselines (B2, B6) (-1), smaller subsets for PersonaMem and LoCoMo (-1), and a 4B judge is weaker than an 8B judge, guarded by the kappa gate (-1). The confirmatory set for H1 keeps about 300 independent histories, so the main hypothesis keeps its statistical power. The full design remains documented and can be run later as an extended execution.

## 2. Clarified scope (2026-11-12)

- The package is the research design; code is not expected yet.
- There is no deadline. The goal is the full version: all seven benchmarks, all baselines and ablations, all 16 metrics.
- All models run locally on a Lenovo Legion 5 (RTX 5060 Laptop 8 GB VRAM, Intel Core i7 13th gen HX, 16 GB DDR5). The judge is a local 4-8B model.

## 3. Issues found and how each was resolved

| # | Issue | Severity | Resolution | Where |
| --- | --- | --- | --- | --- |
| 1 | Documents said `src/memrel` and 17 tests exist; they are not in the folder | Critical | Status corrected to "not started"; prototype output kept; correction entry added to the log (log entries are never edited); rebuild in Phase 1 under git | `08` Section 4, `00_Index.md`, `Experiments/EXPERIMENT_LOG.md` (C-20261112-01) |
| 2 | H2 nearly circular: source signal almost reproduces HaluMem's distractor label | Critical | H2a: multi-signal vs. **source-only** on all memories. H2b: vs. **certainty-only** on the **user-sourced subset**, where source is constant; both required; minimum class size 100 | `05`, `06`, `07`, `08` Section 6.6, paper |
| 3 | Hallucination rate marked "Full" although it is judge-scored | Critical | New status **Anchored**: question-level ground truth from the benchmarks, claim-level decision by the judge; 150 hand-labelled answers; kappa at least 0.7 required before H1 is tested | `02`, `07`, `08` Sections 2, 12.2, 13, paper |
| 4 | Closest systems (REAL, CUPMEM, Zep) not baselines | Critical | **B7 REAL-style** baseline in the same pipeline, second comparator for H1; Zep attempted with the local model, CUPMEM only if code is released; both discussed | `06`, `07`, `08` Section 11, paper |
| 5 | G2 ignored truth discovery and belief revision | Critical | References [37]-[41] added; new survey group G; G2 restated as calibrated, time-aware truth discovery for one user's memory; revision policy framed as non-prioritized belief revision | `03`, `04`, `08` Sections 3.2, 6.2, 7, `09`, paper |
| 6 | No compute or cost estimate | Moderate | Local model stack, VRAM and RAM limits, store-reuse table, GPU-hour estimate (about 390-440 hours), pilot and reduction rule | `08` Sections 14-15 |
| 7 | 8 test users give low power | Moderate | Simulated power check before the freeze; question-level McNemar primary, cluster bootstrap as robustness check | `08` Sections 13, 18 |
| 8 | Timeline unrealistic | Moderate | Replaced by a dependency-ordered plan with gates and fallbacks, no deadline | `08` Section 16 |
| 9 | FactConsolidation tells the model newer facts win | Minor | Already reported only as a recency and scalability test; unchanged | `02` Section 2.5 |
| 10 | Statistical power (8 test users) | Moderate | Stratified confirmatory set for H1; MemConflict development/test split; cross-fitted H2 analysis | `07`, `08` Sections 10, 13 |
| 11 | Synthetic conversations only | Moderate | Real-user memory study; MSC human-written extraction check | `08` Section 12.4 |
| 12 | Small local models | Moderate | Oracle-memory reference; Qwen3-8B re-run | `08` Sections 11, 12.5 |
| 13 | New references unverified | Minor | Checked against Crossref and PDFs where legally available | `09` |

## 4. Feasibility verdict

**Feasible.** Every metric has ground truth, an anchored judge-scored definition or a validated proxy, the datasets are verified, and every component uses established methods. Without a deadline and with local models, the only real constraints are GPU time, capped at about 24 GPU-hours by the execution plan of `08_Research_Methodology.md` Sections 14-16, and ethics approval for the real-user study, uncertain by a factor of two until the pilot in Phase 2 measures it. The plan states which subsets are reduced, in a recorded order, if the measured figure exceeds about 800 GPU-hours.

**Main technical risks on this hardware:** a weak 8B judge (handled by the kappa gate and a two-family majority fallback), 8 GB VRAM (one LLM loaded at a time, 4-bit weights, 8-bit KV cache), 16 GB RAM (streamed JSON, on-disk stores), and sustained laptop load (fixed power limit, temperature logging).

## 5. Publishability

With a clear H1 result (lower hallucination rate than newest-wins B4 and REAL-style B7 at no loss of factual accuracy, on HaluMem and MemConflict), realistic targets are:

- an ACL or EMNLP workshop on memory, knowledge or hallucination;
- a Springer conference or journal (the Springer format in `Paper/Springer/` is ready);
- ACL or EMNLP Findings as a stretch, which would need clear wins over B7 and a well-validated judge.

Running everything on open 8B models on a laptop is also a selling point: the full study is reproducible by anyone with a consumer GPU.

## 6. Paper strategy

1. **Lead result:** H1, lower hallucination rate than B4 and B7 at no loss of factual accuracy, on HaluMem and MemConflict.
2. **Second result:** conflict detection on MemConflict static conflicts, where existing systems are weakest (answer accuracy 0.19-0.44 [8]).
3. **Third result:** H2 calibration, with the user-sourced subset reported prominently.
4. **Fourth result:** H4, validity-based forgetting vs. time decay on Memora.
5. **Efficiency section:** write-side vs. read-side GPU time, which few memory papers report [5], [8].
6. **Honest negatives:** any failed hypothesis reported in full, as required by `07_Research_Hypotheses.md`.

## 7. Remaining actions before implementation

| Action | Owner |
| --- | --- |
| Obtain [40] (J. Symbolic Logic) and [41] (Erkenntnis) through institutional access and confirm the claims made about them | Author |
| Prepare and submit the ethics application for the real-user memory study (consent form, data handling, de-identification) | Author |
| Phase 0 of `08_Research_Methodology.md` Section 16: git, environment, models, HaluMem and MemConflict split seeds | Implementation |

## 8. Outcome of the executed study (2026-11-13)

The study was executed in full within the 10-hour limit (see `Experiments/RESULTS.md` and run R-20261113-01 in the experiment log). Results, reported honestly per benchmark:

| Hypothesis | Verdict | Key number |
|---|---|---|
| H1 answer-level hallucination | Not supported | E1 vs B4: 2 vs 3 discordant (p = 0.81); E1 vs B7: 12 vs 8 (p = 0.25) |
| H1 mechanism (memory level) | Supported in direction | false-update rate 0.069 (E1) vs 0.101 (B4), 0.119 (B7) |
| H2 reliability signals | Supported | +0.047 AUROC over source; +0.222 over certainty on user-sourced memories |
| H3 temporal validity | Not supported | 0.423 vs 0.413 (E4) |
| H4 validity-based forgetting | Not supported | FAMA 0.208 vs 0.247 for time decay |

**Effect on publishability.** A negative answer-level result with a positive memory-level and calibration result is publishable as an analysis paper, provided the judge is validated with the exported human-labelling file (notebook Section 12) and the limitations are stated. The most valuable follow-ups are human validation of the judge, a larger reader (the oracle shows the 4B reader caps accuracy), and better extraction recall (0.43).
