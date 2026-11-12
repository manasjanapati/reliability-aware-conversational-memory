# Research Gaps

Seven gaps follow from the literature survey (`03_Literature_Survey.md`). Each is supported by evidence reported in the cited papers; bracketed numbers refer to `09_References.md` and to the PDFs in `References/`.

| Gap | Statement | Addressed here |
| --- | --- | --- |
| G1 | Recency-based revision | Directly (main objective: conflict detection) |
| G2 | Limited reliability modelling | Directly |
| G3 | Unadjudicated coexistence of old and new memories | Partly |
| G4 | Validity-blind forgetting | Directly |
| G5 | Implicit and cascading conflicts | Out of scope |
| G6 | Fragmented evaluation | Directly (main objective: hallucination rate) |
| G7 | Write-side cost | Measured, not solved |

## G1. Recency-based revision (conflict detection)

Classical (AGM) belief revision requires that a new input be accepted and the old belief set minimally changed [40]; non-prioritized belief revision relaxes this, so that an input can be rejected or only partly accepted [41]. Memory systems implement only the first, "new input wins" behaviour, without asking whether the input is reliable; the reliability-gated policy proposed here is a form of non-prioritized revision. Most systems resolve a conflict by preferring the newest statement: Mem0 lets an LLM choose UPDATE or DELETE [11], Zep invalidates older edges when contradicted [10], Keep Me Updated classifies each pair with REPLACE/APPEND/DELETE [9], and MemoryAgentBench's FactConsolidation even instructs the model that newer facts win [4]. Static conflicts, where a later statement is false and must not overwrite a stable fact, remain the hardest case: no system exceeds a conflict-recognition score of 0.25 on MemConflict, and static-conflict answer accuracy is 0.19-0.44 [8]. In the opposite direction, dialogue contradiction detectors treat every contradiction as an error [16], [17]. Neither line of work separates a genuine change from a false later statement or a condition-dependent value.

## G2. Limited reliability modelling

Estimating how far to trust a claim from the reliability of its sources and from independent corroboration is not new: truth-discovery methods jointly estimate source trustworthiness and claim truth from conflicting providers [37], model dependence between sources so that copied claims are not counted as independent support [38], and are surveyed in [39]. Belief revision formalizes how a set of beliefs should change when new, possibly conflicting information arrives [40], [41]. Truth discovery even has variants for truths that evolve over time and for streaming data [39]. These methods, however, assume many independent sources reporting on the same objects, and the survey [39] does not address calibration of the resulting confidence. They do not handle conversational memory, where there is essentially one source, the user, whose own earlier statements become outdated; where validity must be judged at whatever past or present time a question refers to; and where the store is written by the memory system itself, including content the assistant suggested and the user never confirmed.

Among the surveyed memory systems, only REAL assigns a confidence, and it is derived from linguistic certainty (hedging cues) alone [14]. No described memory system adapts source reliability and corroboration to conversational memory together with attribute volatility, temporal validity and contradiction, and none calibrates the resulting score against labelled validity. This matters because unconfirmed assistant-suggested distractors measurably corrupt memory stores [5], and LLMs prefer evidence that is frequent, early or consistent with their priors rather than reliable [18]. The gap is therefore not the idea of combining signals, but **calibrated, time-aware truth discovery for a single user's conversational memory, used to govern revision, retrieval and forgetting**.

## G3. Unadjudicated coexistence

Stale and updated memories often coexist without a decision about which is valid. In STALE, a representative system retrieves the new evidence in 77.5% of cases yet ranks the outdated memory first in 84-88% of cases, and flags only 3.3% of old memories for update [7]. On HaluMem, most systems omit more than half of required updates, and update accuracy ranges from 25.5% to 62.1% [5].

## G4. Validity-blind forgetting

Forgetting is driven by age (MemoryBank's Ebbinghaus curve [26]) or access frequency (MemoryOS heat-based eviction [28]), or is absent (Generative Agents [24], THEANINE [12]). Meanwhile reliance on obsolete memories grows with time: on Memora, the score reduction from obsolete memories grows from 18 to 30 points between weekly and quarterly timelines, and 64% of sampled recommendation errors come from outdated memories that were not forgotten [6]. The memory survey notes that forgetting is rarely implemented at all [29].

## G5. Implicit and cascading conflicts (out of scope)

Invalidation that requires commonsense inference across related attributes (a change in one attribute that silently invalidates related attributes) remains largely unsolved; memory frameworks reach 5-18% on STALE [7]. This project handles same-attribute implicit conflicts (STALE Type I) but not cascading ones (Type II).

## G6. Fragmented evaluation (hallucination rate)

Studies use different benchmark subsets, inconsistent LoCoMo category labels, and often exclude adversarial questions [11], [30], [28]. Few report operation-level hallucination (extraction, update, QA) together with efficiency, and none of the closest systems' own papers evaluate on an operation-level hallucination benchmark (Table 3 of the literature survey). Existing hallucination taxonomies [20], [23] have no separate category for claims that were true but have been superseded.

## G7. Write-side cost (measured, not solved)

Memory ingestion dominates computational cost, exceeding 2,700 minutes for one system on HaluMem-Medium [5], and MemConflict also reports high write cost [8]. This project reports write cost separately from query cost and measures the saving from its staged conflict detector, but does not set out to minimize ingestion cost.

## From gaps to research questions

| Gap | Research question | Objective | Hypothesis |
| --- | --- | --- | --- |
| G1, G3 | RQ1, RQ3 | O4 | H1, H3 |
| G2 | RQ2 | O3 | H2 |
| G4 | RQ4 | O5 | H4 |
| G6 | RQ1 (evaluation) | O1, O6 | H1 |
| G7 | RQ5 | O6 | descriptive |
| G5 | not addressed | - | - |
