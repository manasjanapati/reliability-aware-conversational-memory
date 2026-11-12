# Literature Survey

## 1. Scope and organization

Research on LLM memory has moved from storing and retrieving interactions, to organizing and updating them, and most recently to judging whether stored memories are still valid. This survey reviews **35 works in six groups ordered by relevance**, from core to background; **within each group, works are discussed in chronological order**. Six further works (group F) are used only for methods. Group G (truth discovery and belief revision, strong support) was added after the audit in `10_Audit_and_Roadmap.md` and is numbered [37]-[41], after group F, so that the numbers of [1]-[36] stay unchanged. Bracketed numbers [n] match `09_References.md` and the PDF file names in `References/` (for example, [5] is `05_Chen_HaluMem - ...pdf`).

**Table 1. Surveyed works by relevance group, in chronological order**

| Group | Relevance to this work | Works |
| --- | --- | --- |
| A. Benchmarks for memory hallucination, conflicts and forgetting | Core: define and measure the target errors | [1]-[8] |
| B. Memory revision and temporal validity | Core: closest methods for resolving conflicts | [9]-[15] |
| C. Contradiction detection and knowledge conflicts | Strong: basis of the conflict detector and consistency metric | [16]-[18] |
| D. Hallucination taxonomy and evaluation | Strong: basis of the claim categories and hallucination rate | [19]-[23] |
| E. Memory architectures and long-context use | Background: design space of memory systems | [24]-[30] |
| F. Methodology (not surveyed) | Models, retrieval, calibration, judge validation | [31]-[36] |
| G. Truth discovery and belief revision | Strong: prior work on source reliability, corroboration and revision of beliefs; positions the reliability model and revision policy | [37]-[41] |

## 2. Group A: Benchmarks for memory hallucination, conflicts and forgetting (core)

**LoCoMo (2024) [1]** evaluates very long-term multi-session dialogues with single-hop, multi-hop, temporal, open-domain and adversarial questions. Long-context models answer only 2.1% of adversarial questions correctly, and retrieval over extracted observations outperforms retrieval over raw dialogue. *Use here:* factual accuracy, evidence-turn retrieval metrics, and adversarial questions as an unsupported-claim hallucination probe.

**LongMemEval (2025) [2]** targets user-assistant chat with 500 questions on information extraction, multi-session reasoning, knowledge update, temporal reasoning and abstention. It decomposes memory design into indexing, retrieval and reading, and shows that fact-augmented keys and time-aware query expansion improve recall; accuracy drops by 30-60% when evidence sits inside long histories. *Use here:* retrieval, temporal reasoning, knowledge update, abstention, scalability (S to M settings), and the time-aware query expansion and Chain-of-Note reading adopted in the read path.

**PersonaMem (2025) [3]** tests whether models track evolving user preferences across up to 60 sessions. Frontier models reach only about 50% accuracy and are weakest at applying the latest preference. *Use here:* personalization accuracy and scalability (32K and 128K settings).

**MemoryAgentBench (2026) [4]** defines four memory competencies: accurate retrieval, test-time learning, long-range understanding and selective forgetting. No method exceeds 28% on multi-hop fact consolidation. Its FactConsolidation task tells the model that newer facts win. *Use here:* recency-resolution and scalability tests (6K to 262K tokens), not reliability.

**HaluMem (2026) [5]** is the first operation-level hallucination benchmark for memory systems, with gold annotations for memory extraction, memory updating and memory question answering, including distractor memories that the assistant mentions but the user never confirms. It shows that hallucinations arise mainly during extraction and updating and propagate to answers: update accuracy is 25.5-62.1%, most systems omit more than half of required updates, and QA hallucination rates are 15-30%. *Use here:* primary benchmark; source of reliability labels (gold memories, distractors, 3,122 update links); extraction, update and QA hallucination metrics.

**Memora (2026) [6]** stresses consolidation and mutation of memories over weekly, monthly and quarterly timelines and introduces Forgetting-Aware Memory Accuracy (FAMA), which penalizes reliance on obsolete memories. The penalty from obsolete memories grows from 18 to 30 points between weekly and quarterly settings, and 64% of sampled recommendation errors come from outdated memories that were not forgotten. *Use here:* primary benchmark for selective forgetting (FAMA).

**STALE (2026) [7]** introduces implicit conflicts, in which a later observation invalidates an earlier belief without explicit negation, including cascading invalidation across related attributes. Memory frameworks reach 5-18% overall; one system retrieves the new evidence in 77.5% of cases yet ranks the outdated memory first in 84-88% of cases. Its prototype CUPMEM adjudicates state at write time. *Use here:* definition of Type I implicit conflicts and premise checking; optional benchmark (only generation scripts are public).

**MemConflict (2026) [8]** treats memory validity as query-conditioned fitness for use and distinguishes dynamic conflicts (a true update), static conflicts (a false later mention) and conditional conflicts (values valid under different conditions). No system exceeds a conflict-recognition score of 0.25, and static-conflict accuracy is 0.19-0.44. *Use here:* primary benchmark for conflict detection; source of the static / dynamic / conditional typology and the volatility ontology.

**Table 2. Summary of surveyed benchmarks, in chronological order**

| Benchmark | Year | Focus | Scale | Key finding |
| --- | --- | --- | --- | --- |
| LoCoMo [1] | 2024 | Long multi-session QA, adversarial questions | 10 public conversations, 1,986 Qs | Long context fails adversarial Qs (2.1%) |
| LongMemEval [2] | 2025 | Extraction, temporal, update, abstention | 500 Qs, about 115K tokens each (S) | 30-60% drop vs. oracle evidence |
| PersonaMem [3] | 2025 | Evolving preferences | about 6K MCQs, 32K-1M tokens | Frontier models about 50% |
| MemoryAgentBench [4] | 2026 | Four memory competencies | 2,071 Qs, 103K-1.4M tokens | Multi-hop consolidation at most 28% |
| HaluMem [5] | 2026 | Operation-level hallucination | 14,948 memory points, 3,467 Qs | Update accuracy 25-62% |
| Memora [6] | 2026 | Forgetting-aware evaluation | 10 personas; 150-300 Qs per timeline | Stale reliance grows with time |
| STALE [7] | 2026 | Implicit and cascading conflicts | 400 scenarios, 1,200 probes | Memory frameworks 5-18% |
| MemConflict [8] | 2026 | Static / dynamic / conditional conflicts | Paper: 12 users; public release: 30 users, 3,750 Qs | Conflict recognition at most 0.25 |

## 3. Group B: Memory revision and temporal validity (core)

**Keep Me Updated (2022) [9]** first framed memory management for outdated information in multi-session dialogue, classifying each old-new memory pair as PASS, REPLACE, APPEND or DELETE. A fine-tuned classifier reached 85% accuracy, while an NLI model used zero-shot reached 72%, showing that commonsense beyond logical contradiction is needed. *Use here:* motivation for not relying on NLI alone; completed-state deletion.

**Zep (2025) [10]** builds a temporal knowledge graph with a bi-temporal model that records when facts are valid and when they were ingested, invalidating older edges when contradicted. *Use here:* bi-temporal schema (event time vs. recording time), hybrid retrieval.

**Mem0 (2025) [11]** extracts salient facts and lets an LLM choose ADD, UPDATE, DELETE or NOOP for each new fact; its graph variant marks obsolete relations invalid. *Use here:* atomic fact extraction; baseline B5; example of recency-driven revision.

**THEANINE (2025) [12]** argues against deleting outdated memories and links them into cause-effect timelines. Its evaluation shows a trade-off: deletion yields fewer contradictory responses (2% vs. 4%) but loses context. *Use here:* superseding instead of deleting, so historical questions remain answerable.

**Memory-R1 (2026) [13]** trains a memory manager and an answer agent with reinforcement learning from only 152 question-answer pairs and outperforms Mem0 on LoCoMo. *Use here:* closest learned-revision system; cardinality handling.

**REAL (2026) [14]** gives each fact a validity interval, a confidence from hedging cues and a relation cardinality, so that single-valued attributes are versioned rather than overwritten and multi-valued attributes coexist. *Use here:* closest system; certainty signal; certainty-only baseline for H2.

**Supersede (2026) [15]** isolates the supersession gap, the loss of accuracy on changed facts under bounded memory: a frontier model drops from 92% to 77% on LongMemEval knowledge-update questions when it must maintain its own memory, and the gap grows with conversation length rather than memory size. *Use here:* evidence for the problem; McNemar testing and cross-family judging practice.

**Table 3. Feature comparison with the closest systems, as reported in their papers**

Y = described and evaluated; D = described, not separately evaluated; P = partial form described; - = not described in the paper (implementation not inspected).

| Feature | Mem0 [11] | Zep [10] | Memory-R1 [13] | REAL [14] | CUPMEM [7] | Proposed |
| --- | --- | --- | --- | --- | --- | --- |
| Statement source used in decisions | - | P (episode provenance) | - | - | - | Planned |
| Linguistic certainty | - | - | - | Y (ablated) | - | Planned |
| Independent corroboration | - | - | - | P (confidence upgrade) | - | Planned |
| Attribute volatility / typing | - | - | - | P (cardinality) | P (state schema) | Planned |
| Temporal validity | P (graph flag) | D (bi-temporal) | - | Y (ablated) | P (status) | Planned |
| Conflict types handled | Dynamic | Dynamic | Learned operations | Dynamic, multi-valued | Dynamic, implicit | Static, dynamic, conditional |
| Historical memory retained | P (graph) | D | - | D | D | Planned |
| Validity-aware forgetting | P (delete) | P (invalidate) | P (learned delete) | - | P (stale) | Planned |
| Calibrated reliability | - | - | - | - | - | Planned |
| Reliability from source and corroboration (truth discovery [37]-[39]) | - | - | - | - | - | Planned |
| Operation-level hallucination evaluation in own paper | - | - | - | - | - | Planned |

## 4. Group C: Contradiction detection and knowledge conflicts (strong support)

**Dialogue NLI (2019) [16]** framed dialogue consistency as natural language inference, building sentence pairs from Persona-Chat labelled entailment, neutral or contradiction. Reranking candidate utterances with a model trained on these pairs reduced persona contradictions.

**DECODE (2021) [17]** defined dialogue contradiction detection over whole conversations, with 17,713 human-written contradicting dialogues across several domains, 4,121 verified by three annotators. Dialogue-specific data supervises contradiction detection much better than general NLI data: an utterance-based RoBERTa detector reached 77.4% on the human-written test set when trained on SNLI and MNLI, 76.5% when trained on Dialogue NLI and 93.2% when trained on DECODE. Detectors that compare utterances explicitly generalized better, and the best detector correlated with human judgments and could evaluate and improve chatbot consistency. *Use here:* the conflict detector's NLI filter is compared with a DECODE-trained filter; the contextual-consistency metric follows DECODE's use of a detector as an evaluator.

Both works treat every contradiction as an error to avoid. In long-term memory a contradiction may instead signal a genuine change, a false later statement or a condition-dependent value [8], so a detector must be combined with temporal and reliability information before memory is revised. This is the core of gap G1.

**Knowledge-conflict survey (2024) [18]** classifies conflicts as context-memory, inter-context and intra-memory and reports that LLMs favour evidence that is frequent, presented early or consistent with their prior beliefs rather than reliable evidence. Conflicting stored memories that are retrieved together form an inter-context conflict, which a memory system can resolve before the LLM reads them. *Use here:* contradiction count K as a reliability signal; motivation for resolving conflicts at write time.

## 5. Group D: Hallucination taxonomy and evaluation (strong support)

**FEVER (2018) [19]** established claim verification against retrieved evidence with three labels: supported, refuted and not enough information.

**Ji et al. (2023) [20]** survey hallucination in natural language generation and distinguish intrinsic hallucination (output that contradicts the source) from extrinsic hallucination (output the source can neither support nor contradict), noting that extrinsic content is not always wrong.

**FActScore (2023) [21]** measures factual precision as the fraction of atomic facts supported by a knowledge source and notes that LLM judges tend to overestimate support.

**CRAG (2024) [22]** shows that a lightweight evaluator can grade retrieved evidence as correct, incorrect or ambiguous and trigger corrective actions, outperforming a large general LLM at this judgment.

**Huang et al. (2025) [23]** survey hallucination in LLMs and separate factuality hallucination (conflict with verifiable real-world facts) from faithfulness hallucination (divergence from the user's instruction, the provided context or the output's own logic), and observe that retrieval-augmented systems can themselves hallucinate.

**Synthesis.** For a memory-grounded assistant, the source is the user's conversation history. Intrinsic hallucinations and FEVER's refuted claims correspond to this project's **false** claims; extrinsic hallucinations and not-enough-information claims correspond to **unsupported** claims. A memory-induced hallucination is a context-inconsistency (faithfulness) failure in which the retrieved context is itself wrong or out of date. Neither taxonomy has a category for a claim that was true and has since been superseded, which is why this work counts **stale** claims separately. The hallucination metric adapts FActScore's atomic-claim decomposition with the time-valid conversation history as the knowledge source; CRAG motivates the light-filter-then-adjudicate design and evidence gating before answering.

## 6. Group E: Memory architectures and long-context use (background)

**Generative Agents (2023) [24]** store a stream of observations and retrieve them by recency, importance and relevance, with periodic reflection; their evaluation documents hallucinated embellishments of memories.

**MemGPT (2023) [25]** manages a hierarchy of context tiers, letting the LLM edit and page its own memory through function calls.

**MemoryBank (2024) [26]** adds hierarchical summaries, a user portrait and an Ebbinghaus-inspired forgetting curve in which memory strength decays with time and is reinforced on recall. *Use here:* the time-decay forgetting comparator for H4.

**Lost in the Middle (2024) [27]** shows that long-context models use relevant information best at the beginning or end of the context and worst in the middle, a reason to retrieve selectively rather than read the whole history.

**MemoryOS (2025) [28]** applies operating-system principles with short-, mid- and long-term tiers and heat-based eviction. *Use here:* heat score as the usage signal for archiving.

**Memory survey (2025) [29]** organizes memory operations into writing, management and reading, and observes that forgetting is rarely implemented.

**A-MEM (2025) [30]** organizes memories as linked Zettelkasten-style notes whose descriptions evolve as new memories arrive. *Use here:* baseline B6.

**Table 4. Comparison of representative memory systems, in chronological order**

| System | Year | Representation | Conflict / update policy | Temporal validity | Confidence model | Forgetting |
| --- | --- | --- | --- | --- | --- | --- |
| Keep Me Updated [9] | 2022 | Summary sentences | Pairwise classifier | No | None | Delete completed states |
| Generative Agents [24] | 2023 | Observation stream, reflections | None | Timestamps only | Importance score | None |
| MemGPT [25] | 2023 | Tiered context, archival store | LLM self-edit | No | None | Queue eviction |
| MemoryBank [26] | 2024 | Turns, summaries, portrait | None | Timestamps only | None | Time decay |
| Zep [10] | 2025 | Temporal knowledge graph | Newest wins | Bi-temporal intervals | None | Soft invalidation |
| Mem0 [11] | 2025 | Atomic facts, graph | LLM ADD/UPDATE/DELETE | Invalid flag (graph) | None | Delete on contradiction |
| MemoryOS [28] | 2025 | Three-tier store | None | No | None | Heat-based eviction |
| A-MEM [30] | 2025 | Linked notes | Note evolution | No | None | None |
| Memory-R1 [13] | 2026 | Fact memory bank | RL-learned ADD/UPDATE/DELETE/NOOP | No | None | Learned deletion |
| REAL [14] | 2026 | Temporal property graph | Cardinality-aware, non-destructive | Validity intervals | Linguistic confidence | None |
| CUPMEM [7] | 2026 | Typed state schema | LLM adjudication | Active / stale status | None | Stale marking |

## 7. Group F: Works used for methods

| Ref | Work | Year | Used for |
| --- | --- | --- | --- |
| [31] | On calibration of modern neural networks | 2017 | Isotonic calibration and expected calibration error of the reliability model |
| [32] | MNLI | 2018 | Training data of the NLI candidate filter |
| [33] | Dense Passage Retrieval | 2020 | Dense half of hybrid retrieval |
| [34] | BEIR | 2021 | Justification for reporting retrieval per benchmark |
| [35] | DeBERTaV3 | 2023 | NLI model architecture for the candidate filter |
| [36] | LLM-as-a-Judge | 2023 | Judge validation: over 80% agreement with humans, but position, verbosity and self-enhancement biases, so a cross-family judge and human checks are used |

## 7a. Group G: Truth discovery and belief revision (strong support)

**Belief revision (1985, 1999) [40], [41].** The AGM framework [40] defines rational revision of a belief set by a new input through postulates; its *success* postulate requires that the new input always be accepted, while the rest of the belief set is changed minimally. Non-prioritized belief revision [41] drops this requirement, so that an input can be rejected, or accepted only in part, when it conflicts with better-supported beliefs. *Use here:* formal framing of the revision policy. Newest-wins memory revision (Mem0, Zep, Keep Me Updated) behaves like prioritized AGM revision; the reliability-gated policy of `08_Research_Methodology.md` Section 7 is a non-prioritized revision operator whose acceptance decision is governed by a calibrated reliability score.

**TruthFinder (2007) [37]** estimates which of several conflicting claims about an object is true by iterating between the trustworthiness of sources and the confidence of claims: claims supported by trustworthy sources are believed, and sources that make believed claims are trusted. *Use here:* the principle behind the source signal S and the corroboration signal N.

**Source dependence (2009) [38]** shows that counting supporting sources is misleading when sources copy one another, and models dependence so that copied claims do not count as independent support. *Use here:* the rule that only *independent* confirmations count toward N: repetitions within one session count once, and assistant turns and summaries, which echo earlier content, never count.

**Truth-discovery survey (2016) [39]** organizes the field by how source reliability and claim truth are jointly estimated, and covers variants for truths that evolve over time (for example, detecting evolving copying relations from sources' update histories) and for streaming data. It does not discuss calibration of the resulting confidence (checked against the PDF). *Use here:* positions the reliability model as truth discovery adapted to a single, changing user, with time-dependent validity and a calibrated output.

**What this group does not cover.** Truth discovery, including its dynamic variants, assumes many independent providers reporting on the same objects, and belief revision is a logical framework without a learned notion of reliability. Neither addresses a single user whose statements become outdated, validity that depends on the time a query refers to, or a memory store written by the system itself, including content the assistant suggested and the user never confirmed. This is the form of gap G2 used in `04_Research_Gaps.md`.

## 8. What the survey establishes

1. The problem is measured and unsolved: update accuracy 25-62% [5], conflict recognition at most 0.25 [8], stale memories ranked first in 84-88% of cases [7], obsolete-memory penalty growing with time [6].
2. Revision is mostly recency-based [9]-[11], which corresponds to prioritized belief revision in which every new input is accepted [40]; non-prioritized revision [41] has not been applied to LLM memory. Meanwhile dialogue contradiction detection treats every contradiction as an error [16], [17]; neither separates a genuine update from a false later statement.
3. Confidence, where it exists in memory systems, comes only from linguistic certainty [14] and is not calibrated; source reliability and independent corroboration, well studied in truth discovery [37]-[39], have not been adapted to a single user's changing, time-dependent memory.
4. Forgetting is driven by age or usage [26], [28], not by validity.
5. Hallucination taxonomies [20], [23] map cleanly onto false and unsupported claims but lack a stale category.

These findings define the seven research gaps in `04_Research_Gaps.md`.
