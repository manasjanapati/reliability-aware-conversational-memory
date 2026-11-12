# -*- coding: utf-8 -*-
"""Single source of truth for the IEEE paper. build_paper.py renders it to .docx and .tex.

Markup inside text:  \\cite{key1,key2}  -> [n] numbering by first appearance (IEEE)
                      **bold**          $math$          @{tablekey} -> table number (Roman)
Block types: ("h1", title) ("h2", title) ("p", text) ("list", [items]) ("enum", [items])
             ("eq", latex, plain_text) ("table", caption, headers, rows, widths_in, wide, key)
             ("fig", file, caption, wide) ("note", text) -> italic placeholder paragraph
"""

TITLE = ("Toward Reliability-Aware Long-Term Conversational Memory for Reducing "
         "Memory-Induced Hallucinations in Large Language Models")

AUTHORS = [
    ("Author Name 1", "M.Tech, Department of Computer Science and Engineering", "Institution Name, City, Country", "email@domain"),
    ("Author Name 2 (Supervisor)", "Department of Computer Science and Engineering", "Institution Name, City, Country", "email@domain"),
]

ABSTRACT = (
    "Large language model (LLM) assistants increasingly rely on external long-term memory to personalize "
    "multi-session interactions. Stored memories, however, may be fabricated during extraction, become outdated "
    "as a user's circumstances change, or contradict one another, and such errors propagate into fluent but "
    "incorrect responses, a phenomenon we refer to as memory-induced hallucination. Benchmark studies report that "
    "current memory systems update memories correctly in only 25-62% of required cases, hallucinate in 15-30% of "
    "memory-grounded answers, and recognize at most 25% of contradictory memories. This paper formalizes the "
    "problem, surveys 35 works on memory benchmarks, memory revision, dialogue contradiction detection, "
    "hallucination, memory architectures, truth discovery and belief revision, ordered by relevance and date, and compares the closest systems feature by feature. Existing systems "
    "predominantly resolve conflicts in favor of the most recent statement, estimate confidence at most from "
    "linguistic certainty, and forget by age or access frequency rather than by validity. We therefore propose a "
    "benchmark-driven investigation of calibrated multi-signal memory reliability, a form of time-aware truth discovery for a single user, and its use to govern "
    "conflict-aware revision and validity-aware forgetting. We formulate five research questions and six "
    "objectives, and specify the methodology: a structured memory schema, an NLI-first conflict detector, a "
    "reliability model trained and calibrated with user-level grouped validation, a reliability-gated revision "
    "policy, temporal retrieval with status-based forgetting, and a comparative evaluation against seven baselines on four primary and "
    "three secondary public benchmarks covering memory quality, LLM performance and system performance, using only open 4-8B models on a single consumer GPU. "
    "In the executed study, the reliability score was predictive and calibrated (AUROC gain of 0.047 over statement source and 0.222 over "
    "linguistic certainty on user-stated memories) and reliability gating reduced false memory overwrites by about a third, but with a 4B "
    "reader the answer-level hallucination rate did not differ from newest-wins revision."
)

INDEX_TERMS = ("Large language models, long-term memory, hallucination, conversational agents, knowledge "
               "conflicts, memory revision, selective forgetting, calibration, personalization")

Y, P, N = "Y", "P", "–"

BLOCKS = [
    # ------------------------------------------------------------------ I
    ("h1", "Introduction"),
    ("p", "Large language models (LLMs) are now deployed as personal assistants, tutors and companions that interact "
          "with the same user over weeks or months. Because an LLM is stateless across sessions and its context window "
          "is finite, such assistants depend on an external long-term memory that extracts information from past "
          "conversations, stores it, and retrieves it when a new query arrives \\cite{memsurvey,memgpt}. Systems such "
          "as MemoryBank, MemGPT, A-MEM, Mem0, Zep and MemoryOS have shown that external memory improves recall and "
          "personalization while using far fewer tokens than placing the entire history in context "
          "\\cite{memorybank,memgpt,amem,mem0,zep,memoryos}, where relevant evidence is also used less effectively "
          "\\cite{lostmiddle}."),
    ("p", "Memory, however, introduces a new failure mode. Information about a user changes over time: people move, "
          "change jobs, recover from illness and revise their preferences. A memory that was correct when written can "
          "become obsolete, a later statement can be mistaken or merely hypothetical, and an assistant's own suggestion "
          "can be stored as if the user had said it. When such invalid memories are retrieved, the LLM produces "
          "answers that are fluent, confident and wrong, a case of hallucination, the generation of content that is "
          "unfaithful to its source or to verifiable facts \\cite{halsurvey,llmhalsurvey}. HaluMem terms these errors memory hallucinations and shows "
          "that they arise mainly in the extraction and updating stages and then propagate to question answering "
          "\\cite{halumem}. Long-context models do not remove the problem: performance drops by 30-60% when relevant "
          "evidence is embedded in long histories \\cite{longmemeval}, and long-context models are easily misled by "
          "adversarial questions \\cite{locomo}."),
    ("p", "Recent work has started to examine this problem from several directions. Benchmarks now evaluate "
          "operation-level hallucination \\cite{halumem}, typed memory conflicts \\cite{memconflict}, forgetting of "
          "obsolete information \\cite{memora,mab} and implicit invalidation of stored beliefs \\cite{stale}. Memory "
          "systems have introduced update operations \\cite{kmu,mem0}, learned memory operations \\cite{memoryr1}, "
          "temporal validity intervals \\cite{zep,real}, confidence scores \\cite{real} and write-time state "
          "adjudication \\cite{stale}. Each of these addresses part of the problem. Among the systems surveyed here, "
          "however, none estimates a calibrated reliability from several kinds of evidence and uses that estimate to "
          "govern both revision and forgetting; most still treat the newer of two conflicting memories as correct "
          "(Table @{closest})."),
    ("p", "This paper reports the first phase of a research project that addresses this gap. The intended contribution "
          "is not a new memory primitive but the operationalization and empirical evaluation of multi-signal memory "
          "reliability and its interaction with revision and forgetting. Specifically, the paper contributes:"),
    ("enum", [
        "a formal problem formulation of memory-induced hallucination that separates stale, false and unsupported claims and does not penalize justified abstention;",
        "a structured survey of 35 works, grouped by relevance and ordered by date, including truth discovery and belief revision, and a feature-by-feature comparison with the five closest systems;",
        "seven research gaps, each supported by evidence reported in the surveyed literature;",
        "five research questions and six objectives for a reliability-aware memory management framework;",
        "a methodology that traces each component to prior work and specifies leakage-free training, baselines, ablations, metrics, statistical tests and a compute budget on seven public benchmarks, runnable with open models on one 8 GB GPU.",
    ]),
    ("p", "The remainder of the paper is organized as follows. Section II states and formalizes the problem. Section III "
          "surveys related work and identifies research gaps. Sections IV and V present the research questions and "
          "objectives. Section VI describes the proposed methodology. Section VII reports the experimental results and "
          "Section VIII concludes."),

    # ------------------------------------------------------------------ II
    ("h1", "Problem Statement"),
    ("h2", "Memory-Induced Hallucination"),
    ("p", "Following HaluMem \\cite{halumem}, we distinguish memory hallucination, which occurs while storing, "
          "updating or retrieving memories, from generation hallucination, which occurs when the LLM composes an "
          "answer. The former is an upstream cause of the latter. In the taxonomy of Huang et al., it produces faithfulness hallucinations whose "
          "context, the retrieved memory, is itself wrong or outdated \\cite{llmhalsurvey}. We consider four types of memory error:"),
    ("list", [
        "**Fabricated memories:** content that the user never stated, for example an assistant's unconfirmed suggestion or an embellished detail stored as a user fact \\cite{halumem,genagents}.",
        "**Stale memories:** facts that were true when stored but have been superseded, such as a previous city of residence \\cite{memora,supersede}.",
        "**Unresolved conflicts:** mutually incompatible memories that coexist without a decision about which is valid, including later contradictions that should not overwrite a stable fact \\cite{memconflict,stale}.",
        "**Omitted updates:** required revisions that are never applied, leaving the old value active \\cite{halumem}.",
    ]),
    ("p", "A fifth, query-side failure follows from these: when a user's question presupposes an outdated fact, the "
          "assistant accepts the false premise instead of correcting it \\cite{stale,theanine}."),
    ("h2", "Empirical Evidence"),
    ("p", "The surveyed benchmarks provide consistent evidence that the problem is unsolved. Each figure below is as "
          "reported by the benchmark's authors for the named systems, benchmark version and metric; the figures are "
          "not directly comparable across benchmarks."),
    ("list", [
        "HaluMem-Medium, memory-updating task: update accuracy ranges from 25.5% (Mem0) to 62.1% (MemOS); most systems omit more than 50% of required updates, and question-answering hallucination rates are 15-30% \\cite{halumem}.",
        "MemConflict (12-user set reported in the paper): no system exceeds a conflict-recognition score of 0.25, and answer accuracy on static conflicts, where a later false mention must not overwrite a stable fact, is 0.19-0.44 \\cite{memconflict}.",
        "STALE: memory frameworks reach 5-18% overall accuracy on implicit conflicts; one representative system retrieves the new evidence in 77.5% of cases yet ranks the outdated memory first in 84-88% of cases \\cite{stale}.",
        "Memora: for memory agents, the score reduction caused by relying on obsolete memories grows from 18 to 30 points between the weekly and quarterly settings, and 64% of sampled recommendation errors stem from outdated memories that were not forgotten \\cite{memora}.",
        "Supersede, LongMemEval knowledge-update questions: a frontier model drops from 92% to 77% accuracy when it must maintain its own bounded memory instead of reading the full context \\cite{supersede}.",
    ]),
    ("h2", "Formal Formulation"),
    ("p", "Let the interaction history up to turn $t$ be a sequence of user utterances, assistant responses and timestamps. "
          "A memory system maintains a store $M_t$ through a write operator $W$ that extracts, updates and forgets memories "
          "after each new interaction $x_t$:"),
    ("eq", r"M_t = W\left(M_{t-1},\, x_t\right)", "M_t = W(M_{t-1}, x_t)"),
    ("p", "Each memory $m \\in M_t$ describes an attribute of a subject with a value and associated metadata. Given a query $q$ "
          "at time $t$, a read operator $R$ selects memories and a generator $G$ produces the answer:"),
    ("eq", r"\hat{y} = G\left(q,\, R(q, M_t)\right)", "ŷ = G(q, R(q, M_t))"),
    ("p", "Let $S_t$ denote the set of facts about the user that are established by the conversation history and valid "
          "at time $t$, and let $F(\\hat{y})$ be the set of atomic claims asserted in the answer \\cite{factscore}. Each claim "
          "$f \\in F(\\hat{y})$ is assigned to one of four categories: **supported** if $f \\in S_t$; **stale** if $f$ was "
          "established and valid earlier but has since been superseded; **false** if $f$ is contradicted by the history; "
          "and **unsupported** if the history neither establishes nor contradicts it. An answer is hallucinated if it "
          "contains at least one stale, false or unsupported claim, and the hallucination rate over a query set $Q$ is"),
    ("eq", r"h(\hat{y}) = \mathbb{1}\left[\exists f \in F(\hat{y}) : f \notin S_t\right], \quad HR = \frac{1}{|Q|}\sum_{q \in Q} h(\hat{y}_q)",
           "h(ŷ) = 1[∃ f ∈ F(ŷ) : f ∉ S_t],   HR = (1/|Q|) Σ_q h(ŷ_q)"),
    ("p", "An abstention such as \"I don't know\" asserts no claim and is therefore not a hallucination. For answerable "
          "questions it is scored as incorrect in factual accuracy, and abstention rates are reported separately. A "
          "hallucination is memory-induced when the offending claim can be traced to a retrieved memory, that is, when the "
          "memory store is wrong or a memory is used outside its period of validity. The category counts are reported "
          "alongside $HR$ so that stale, false and unsupported errors can be distinguished."),
    ("h2", "Research Problem"),
    ("p", "Existing long-term memory systems store and retrieve user information effectively but do not reliably decide "
          "which stored memory is still valid and trustworthy before using it. The problem addressed by this research "
          "is to design the write operator $W$ and the read operator $R$ such that the memory-induced hallucination rate is "
          "minimized while factual accuracy, contextual consistency and personalization are preserved, at a "
          "computational cost acceptable for interactive use."),

    # ------------------------------------------------------------------ III
    ("h1", "Literature Survey"),
    ("p", "Research on LLM memory has progressed from storing and retrieving interactions, to organizing and updating "
          "them, and most recently to judging their validity. We review 35 works in six groups ordered by relevance to "
          "the problem, from core to background: benchmarks that measure memory hallucination, conflicts and forgetting; "
          "work on memory revision and temporal validity; dialogue contradiction detection and knowledge conflicts, "
          "which underpin conflict detection; hallucination taxonomies and evaluation methods, which underpin the "
          "hallucination metric; memory architectures; and truth discovery and belief revision, which underpin the "
          "reliability model and the revision policy. Within each group, works are discussed in chronological "
          "order, and the reference list follows the same groups and order (Table @{groups}). Six further references "
          "are used only for methods in Section VI; they and the truth-discovery and belief-revision group are listed last."),
    ("table", "Surveyed Works by Relevance Group, in Chronological Order",
        ["Group", "Relevance to this work", "Works"],
        [
            ["A. Memory-hallucination benchmarks", "Core: define and measure the target errors", "\\cite{locomo,longmemeval,personamem,mab,halumem,memora,stale,memconflict}"],
            ["B. Memory revision and temporal validity", "Core: closest methods for resolving conflicts", "\\cite{kmu,zep,mem0,theanine,memoryr1,real,supersede}"],
            ["C. Contradiction detection, knowledge conflicts", "Strong: basis of the conflict detector and consistency metric", "\\cite{dnli,decode,kcsurvey}"],
            ["D. Hallucination taxonomy and evaluation", "Strong: basis of the claim categories and hallucination rate", "\\cite{fever,halsurvey,factscore,crag,llmhalsurvey}"],
            ["E. Memory architectures", "Background: design space of memory systems", "\\cite{genagents,memgpt,memorybank,lostmiddle,memoryos,memsurvey,amem}"],
            ["F. Truth discovery, belief revision", "Strong: source reliability, corroboration and revision of beliefs", "\\cite{agm,nonprior,truthfinder,sourcedep,tdsurvey}"],
        ], [1.25, 1.45, 0.8], False, "groups"),

    # A
    ("h2", "Benchmarks for Memory Hallucination, Conflicts and Forgetting"),
    ("p", "LoCoMo (2024) evaluates very long-term multi-session dialogues through single-hop, multi-hop, temporal, "
          "open-domain and adversarial questions, and finds that long-context models answer only 2.1% of adversarial "
          "questions correctly, while retrieval over extracted observations outperforms raw dialogue retrieval "
          "\\cite{locomo}. LongMemEval (2025) targets user-assistant chat with 500 questions on information extraction, "
          "multi-session reasoning, knowledge update, temporal reasoning and abstention; it decomposes memory design "
          "into indexing, retrieval and reading and shows that fact-augmented keys and time-aware query expansion "
          "improve recall \\cite{longmemeval}. PersonaMem (2025) evaluates whether models track evolving preferences "
          "across up to 60 sessions and finds that frontier models reach only about 50% accuracy, being weakest at "
          "applying the latest preference \\cite{personamem}. MemoryAgentBench (2026) defines four competencies, accurate "
          "retrieval, test-time learning, long-range understanding and selective forgetting, and reports that no method "
          "exceeds 28% on multi-hop fact consolidation \\cite{mab}."),
    ("p", "The most recent benchmarks target validity directly. HaluMem (2026) is the first operation-level "
          "hallucination benchmark, providing gold annotations for memory extraction, memory updating and memory "
          "question answering, including distractor memories that the assistant mentions but the user never confirms "
          "\\cite{halumem}. Memora (2026) stresses memory consolidation and mutation over weeks to quarters and "
          "introduces Forgetting-Aware Memory Accuracy (FAMA), which penalizes reliance on obsolete memories "
          "\\cite{memora}. STALE (2026) introduces implicit conflicts, in which a later observation invalidates an "
          "earlier belief without explicit negation, including cascading invalidation across related attributes, and "
          "probes state resolution, premise resistance and implicit policy adaptation \\cite{stale}. MemConflict (2026) "
          "treats memory validity as query-conditioned fitness for use and distinguishes dynamic conflicts (a true "
          "update), static conflicts (a false later mention) and conditional conflicts (values valid under different "
          "conditions) \\cite{memconflict}."),
    ("table", "Summary of Surveyed Benchmarks, in Chronological Order",
        ["Benchmark", "Year", "Focus", "Scale", "Key finding"],
        [
            ["LoCoMo \\cite{locomo}", "2024", "Long multi-session QA, adversarial questions", "10 public conv., 1,986 Qs", "Long context fails adversarial Qs (2.1%)"],
            ["LongMemEval \\cite{longmemeval}", "2025", "Extraction, temporal, update, abstention", "500 Qs, ~115K tokens each", "30-60% drop vs. oracle evidence"],
            ["PersonaMem \\cite{personamem}", "2025", "Evolving preferences", "~6K MCQs, 32K-1M tokens", "Frontier models ~50%"],
            ["MemoryAgentBench \\cite{mab}", "2026", "Four memory competencies", "2,071 Qs, 103K-1.4M tokens", "Multi-hop forgetting <= 28%"],
            ["HaluMem \\cite{halumem}", "2026", "Operation-level hallucination", "14,948 memory points, 3,467 Qs", "Update accuracy 25-62%"],
            ["Memora \\cite{memora}", "2026", "Forgetting-aware evaluation", "10 personas; 150-300 Qs per timeline", "Stale reliance grows with time"],
            ["STALE \\cite{stale}", "2026", "Implicit and cascading conflicts", "400 scenarios, 1,200 probes", "Memory frameworks 5-18%"],
            ["MemConflict \\cite{memconflict}", "2026", "Static / dynamic / conditional conflicts", "Paper: 12 users, ~1,490 Qs; public release: 30 users, 3,750 Qs", "Conflict recognition <= 0.25"],
        ], [1.3, 0.45, 1.85, 1.95, 1.65], True, "bench"),

    # B
    ("h2", "Memory Revision and Temporal Validity"),
    ("p", "Keep Me Updated (2022) first framed memory management for outdated information in multi-session dialogue, "
          "classifying each pair of old and new memory sentences as PASS, REPLACE, APPEND or DELETE; a fine-tuned "
          "classifier reached 85% accuracy, whereas a natural language inference (NLI) model used zero-shot reached 72%, "
          "showing that commonsense beyond logical contradiction is required \\cite{kmu}. Zep (2025) builds a temporal "
          "knowledge graph with a bi-temporal model that records when facts are valid and when they were ingested, "
          "invalidating older edges when they are contradicted \\cite{zep}. Mem0 (2025) extracts salient facts and lets an "
          "LLM choose among ADD, UPDATE, DELETE and NOOP for each new fact, while its graph variant marks obsolete "
          "relations invalid \\cite{mem0}. THEANINE (2025) argues against deleting outdated memories, linking them into "
          "cause-effect timelines; its evaluation reveals a trade-off, as deletion yields fewer contradictory responses "
          "(2% versus 4%) but loses context \\cite{theanine}."),
    ("p", "Memory-R1 (2026) trains the memory manager and answer agent with reinforcement learning from only 152 "
          "question-answer pairs and outperforms Mem0 on LoCoMo \\cite{memoryr1}. REAL (2026) represents each fact with a "
          "validity interval, a confidence score derived from hedging cues and a relation cardinality, so that "
          "single-valued attributes are versioned rather than overwritten and multi-valued attributes coexist "
          "\\cite{real}. Supersede (2026) isolates the supersession gap, the loss of accuracy on changed facts under "
          "bounded memory, and shows that it grows with conversation length rather than memory size \\cite{supersede}. "
          "STALE's prototype CUPMEM (2026) adjudicates at write time whether an old memory should be kept, marked stale, "
          "replaced or marked unknown, and blocks queries that presuppose a stale state \\cite{stale}. Table @{systems} "
          "compares these systems with the memory architectures of Section III-E."),
    ("table", "Comparison of Representative Memory Systems, in Chronological Order",
        ["System", "Representation", "Conflict / update policy", "Temporal validity", "Confidence model", "Forgetting"],
        [
            ["Keep Me Updated \\cite{kmu} (2022)", "Summary sentences", "Pairwise classifier", "No", "None", "Delete completed states"],
            ["Generative Agents \\cite{genagents} (2023)", "Observation stream, reflections", "None", "Timestamps only", "Importance score", "None"],
            ["MemGPT \\cite{memgpt} (2023)", "Tiered context, archival store", "LLM self-edit", "No", "None", "Queue eviction"],
            ["MemoryBank \\cite{memorybank} (2024)", "Turns, summaries, portrait", "None", "Timestamps only", "None", "Time decay"],
            ["Zep \\cite{zep} (2025)", "Temporal knowledge graph", "Newest wins", "Bi-temporal intervals", "None", "Soft invalidation"],
            ["Mem0 \\cite{mem0} (2025)", "Atomic facts, graph", "LLM ADD/UPDATE/DELETE", "Invalid flag (graph)", "None", "Delete on contradiction"],
            ["MemoryOS \\cite{memoryos} (2025)", "Three-tier store", "None", "No", "None", "Heat-based eviction"],
            ["A-MEM \\cite{amem} (2025)", "Linked notes", "Note evolution", "No", "None", "None"],
            ["Memory-R1 \\cite{memoryr1} (2026)", "Fact memory bank", "RL-learned ADD/UPDATE/DELETE/NOOP", "No", "None", "Learned deletion"],
            ["REAL \\cite{real} (2026)", "Temporal property graph", "Cardinality-aware, non-destructive", "Validity intervals", "Linguistic confidence", "None"],
            ["CUPMEM \\cite{stale} (2026)", "Typed state schema", "LLM adjudication", "Active / stale status", "None", "Stale marking"],
        ], [1.3, 1.2, 1.4, 1.1, 1.05, 1.15], True, "systems"),

    # C
    ("h2", "Contradiction Detection in Dialogue and Knowledge Conflicts"),
    ("p", "Dialogue NLI (2019) framed the consistency of dialogue agents as natural language inference, building "
          "sentence pairs from Persona-Chat labelled as entailment, neutral or contradiction; reranking candidate "
          "utterances with a model trained on these pairs reduced persona contradictions \\cite{dnli}. DECODE (2021) "
          "defined dialogue contradiction detection over whole conversations and collected 17,713 human-written "
          "contradicting dialogues across several domains, 4,121 of them verified by three annotators \\cite{decode}. "
          "It showed that this data supervises contradiction detection better than general and dialogue NLI data: an "
          "utterance-based RoBERTa detector reached 77.4% on the human-written test set when trained on SNLI and MNLI, "
          "76.5% when trained on Dialogue NLI and 93.2% when trained on DECODE. Detectors that compare utterances "
          "explicitly generalized better than detectors reading the dialogue as one sequence, and the best detector "
          "correlated with human judgments and could be used to evaluate and improve chatbot consistency "
          "\\cite{decode}. Both works treat every contradiction as an error to avoid. In long-term memory, however, a "
          "contradiction may signal a genuine change, a false later statement or a condition-dependent value "
          "\\cite{memconflict}, so a contradiction detector must be combined with temporal and reliability information "
          "before memory is revised."),
    ("p", "The knowledge-conflict survey (2024) classifies conflicts as context-memory, inter-context and intra-memory, "
          "and reports that LLMs favor evidence that is frequent, presented early or consistent with their prior "
          "beliefs, rather than evidence that is reliable \\cite{kcsurvey}. Conflicting stored memories that are "
          "retrieved together form an inter-context conflict, which a memory system can resolve before the LLM reads "
          "them instead of leaving the choice to these preferences."),

    # D
    ("h2", "Hallucination Taxonomy and Evaluation"),
    ("p", "FEVER (2018) established claim verification against retrieved evidence with three labels, supported, "
          "refuted and not enough information \\cite{fever}. The survey of Ji et al. (2023) on hallucination in natural "
          "language generation distinguishes intrinsic hallucination, output that contradicts the source, from "
          "extrinsic hallucination, output that the source can neither support nor contradict, and notes that "
          "extrinsic content is not always wrong \\cite{halsurvey}. FActScore (2023) measures factual precision as the "
          "fraction of atomic facts supported by a knowledge source and notes that LLM judges tend to overestimate "
          "support \\cite{factscore}. CRAG (2024) shows that a lightweight evaluator can grade retrieved evidence as "
          "correct, incorrect or ambiguous and trigger corrective actions, outperforming a large general-purpose LLM at "
          "this judgment \\cite{crag}. The survey of Huang et al. (2025) on hallucination in LLMs separates factuality "
          "hallucination, a discrepancy with verifiable real-world facts, from faithfulness hallucination, a divergence "
          "from the user's instruction, the provided context or the output's own logic, and observes that "
          "retrieval-augmented systems can themselves hallucinate \\cite{llmhalsurvey}."),
    ("p", "For a memory-grounded assistant, the source is the user's conversation history. Its intrinsic and "
          "extrinsic hallucinations, or FEVER's refuted and not-enough-information claims, therefore correspond to the "
          "false and unsupported claim categories of Section II-C, and a memory-induced hallucination is a "
          "context-inconsistency failure in which the retrieved context is itself wrong or out of date. Neither "
          "taxonomy separates a claim that was true and has since been superseded, which is why this work counts "
          "stale claims as a separate category."),

    # E
    ("h2", "Memory Architectures"),
    ("p", "Generative Agents (2023) store a stream of natural-language observations and retrieve them by a weighted "
          "combination of recency, importance and relevance, with periodic reflection; their evaluation documents "
          "hallucinated embellishments of memories \\cite{genagents}. MemGPT (2023) manages a hierarchy of context "
          "tiers, letting the LLM edit and page its own memory through function calls \\cite{memgpt}. MemoryBank (2024) "
          "adds hierarchical summaries, a user portrait and an Ebbinghaus-inspired forgetting curve in which memory "
          "strength decays with time and is reinforced on recall \\cite{memorybank}. Lost in the Middle (2024) shows "
          "that long-context models use relevant information best at the beginning or end of the context and worst in "
          "the middle, a reason to retrieve selectively rather than read the whole history \\cite{lostmiddle}. MemoryOS "
          "(2025) applies operating-system principles with short-, mid- and long-term tiers and heat-based eviction "
          "\\cite{memoryos}. The memory survey of Zhang et al. (2025) organizes memory operations into writing, "
          "management and reading, and observes that forgetting is rarely implemented \\cite{memsurvey}. A-MEM (2025) "
          "organizes memories as linked Zettelkasten-style notes whose descriptions evolve as new memories arrive "
          "\\cite{amem}."),

    ("h2", "Truth Discovery and Belief Revision"),
    ("p", "Belief revision studies how a set of beliefs should change when new, possibly conflicting information "
          "arrives. The AGM framework (1985) characterizes rational revision by postulates, including a success "
          "postulate under which the new input is always accepted while the rest of the belief set is changed "
          "minimally \\cite{agm}. Non-prioritized belief revision (1999) relaxes this requirement, so that an input can "
          "be rejected, or accepted only in part, when it conflicts with better-supported beliefs \\cite{nonprior}. "
          "Newest-wins memory revision behaves like prioritized revision; the policy proposed in Section VI is a "
          "non-prioritized operator whose acceptance decision is governed by a calibrated reliability score."),
    ("p", "Truth discovery estimates which of several conflicting claims is true by jointly estimating the "
          "trustworthiness of their sources. TruthFinder (2007) iterates between source trustworthiness and claim "
          "confidence \\cite{truthfinder}; Dong et al. (2009) show that sources copying one another must not be counted "
          "as independent support and model this dependence \\cite{sourcedep}; and the survey of Li et al. (2016) "
          "organizes the field by how source reliability and claim truth are estimated, including variants for truths that "
          "evolve over time and for streaming data \\cite{tdsurvey}. These methods assume many independent providers "
          "reporting on the same objects. They do not address a single user whose own "
          "statements become outdated, validity that depends on the time a query refers to, or a store written by "
          "the memory system itself, including assistant suggestions the user never confirmed. The reliability model "
          "of Section VI-E adapts their two central ideas, source reliability and independent corroboration, to that "
          "setting."),
    ("h2", "Closest Work"),
    ("p", "Table @{closest} compares the proposed design with the five systems closest to it, using only what each "
          "paper reports. Cells distinguish four cases: Y, the capability is described and evaluated, as a whole system "
          "or in an ablation; D, it is described but not separately evaluated; P, a partial form is described; and a "
          "dash, the paper does not describe it. Implementations were not inspected, so a dash does not mean a system "
          "lacks the capability, and no cell claims that a capability is not implemented. Mem0 and Zep have been "
          "evaluated on HaluMem by its authors \\cite{halumem}; the last row refers only to each system's own paper. "
          "REAL already combines linguistic confidence with validity intervals and non-destructive versioning "
          "\\cite{real}; CUPMEM already adjudicates stale state at write time and blocks stale premises \\cite{stale}; "
          "Memory-R1 learns revision operations from task reward \\cite{memoryr1}; and Zep maintains bi-temporal "
          "validity \\cite{zep}. Combining source reliability with corroboration is established in truth discovery "
          "\\cite{truthfinder,tdsurvey}, but not for conversational memory. The design space left open is a reliability "
          "estimate that adapts these signals to one changing user, adds time-dependent validity, is calibrated against "
          "labelled validity, and is used consistently by revision, retrieval and forgetting, together with an "
          "evaluation on operation-level hallucination benchmarks."),
    ("table", "Feature Comparison With the Closest Systems, as Reported in Their Papers",
        ["Feature", "Mem0", "Zep", "Memory-R1", "REAL", "CUPMEM", "Proposed"],
        [
            ["Statement source used in decisions", N, "P (episode provenance)", N, N, N, "Planned"],
            ["Linguistic certainty", N, N, N, "Y (ablated)", N, "Planned"],
            ["Independent corroboration", N, N, N, "P (confidence upgrade)", N, "Planned"],
            ["Attribute volatility / typing", N, N, N, "P (cardinality)", "P (state schema)", "Planned"],
            ["Temporal validity", "P (graph flag)", "D (bi-temporal)", N, "Y (ablated)", "P (status)", "Planned"],
            ["Conflict types handled", "Dynamic", "Dynamic", "Learned operations", "Dynamic, multi-valued", "Dynamic, implicit", "Static, dynamic, conditional"],
            ["Historical memory retained", "P (graph)", "D", N, "D", "D", "Planned"],
            ["Validity-aware forgetting", "P (delete)", "P (invalidate)", "P (learned delete)", N, "P (stale)", "Planned"],
            ["Calibrated reliability", N, N, N, N, N, "Planned"],
            ["Operation-level hallucination evaluation in own paper", N, N, N, N, N, "Planned"],
        ], [1.65, 0.8, 0.95, 0.9, 1.0, 0.95, 0.95], True, "closest"),
    ("p", "Y: described and evaluated; D: described, not separately evaluated; P: partial form described; –: not "
          "described in the paper (implementation not inspected)."),
    ("h2", "Research Gaps"),
    ("p", "The survey reveals the following gaps."),
    ("list", [
        "**G1 (Recency-based revision):** Most systems resolve conflicts by preferring the newest statement \\cite{mem0,zep,kmu,mab}, which corresponds to prioritized belief revision \\cite{agm}; non-prioritized revision \\cite{nonprior} has not been applied to LLM memory. Static conflicts, where a later statement is false, remain the hardest case \\cite{memconflict}. Conversely, dialogue contradiction detectors treat every contradiction as an error \\cite{dnli,decode}; neither line of work separates a genuine change from a false later statement.",
        "**G2 (Limited reliability modelling):** Truth discovery combines source reliability and independent corroboration for static claims from many providers \\cite{truthfinder,sourcedep,tdsurvey}. Among the surveyed memory systems, only REAL assigns confidence, derived from linguistic certainty \\cite{real}. None adapts source reliability and corroboration to a single user's changing memory together with attribute volatility and time-dependent validity, or calibrates the result, although unconfirmed assistant-suggested distractors measurably corrupt memory stores \\cite{halumem}.",
        "**G3 (Unadjudicated coexistence):** Stale and updated memories often coexist without a decision; a representative system flags only 3.3% of old memories for update \\cite{stale}, and most systems omit more than half of required updates \\cite{halumem}.",
        "**G4 (Validity-blind forgetting):** Forgetting is driven by age or access frequency \\cite{memorybank,memoryos} or is absent \\cite{genagents,theanine}, while reliance on obsolete memories grows over time \\cite{memora}.",
        "**G5 (Implicit and cascading conflicts):** Invalidation that requires commonsense inference across related attributes remains largely unsolved \\cite{stale}.",
        "**G6 (Fragmented evaluation):** Studies use different benchmark subsets, inconsistent LoCoMo category labels and exclude adversarial questions \\cite{mem0,amem,memoryos}; few report operation-level hallucination together with efficiency.",
        "**G7 (Write-side cost):** Memory ingestion dominates computational cost, exceeding 2,700 minutes for one system on HaluMem-Medium \\cite{halumem,memconflict}.",
    ]),
    ("p", "This research addresses G1, G2, G4 and G6 directly and G3 partly; G5 is out of scope, and G7 is measured "
          "rather than solved."),

    # ------------------------------------------------------------------ IV
    ("h1", "Research Questions"),
    ("p", "The research is guided by four core questions (RQ1-RQ4) and one descriptive question (RQ5)."),
    ("list", [
        "**RQ1 (Hallucination reduction):** Does reliability-aware memory revision reduce memory-induced hallucination compared with recency-based revision and with no revision, without reducing factual accuracy?",
        "**RQ2 (Reliability signals):** Which signals, namely statement source, linguistic certainty, corroboration, recency and attribute volatility, predict whether a stored memory is valid, does their combination add predictive value beyond statement source alone, and how well calibrated is it?",
        "**RQ3 (Temporal reasoning):** Do validity intervals and time-aware retrieval improve conflict detection and temporal question answering over similarity-only retrieval?",
        "**RQ4 (Selective forgetting):** Does validity-based selective forgetting reduce reliance on obsolete memories without degrading recall and personalization, compared with no forgetting and time-decay forgetting?",
        "**RQ5 (Cost and scalability):** What latency, token and storage overhead does the framework introduce, and how does it scale with conversation length?",
    ]),

    # ------------------------------------------------------------------ V
    ("h1", "Research Objectives"),
    ("p", "To answer these questions, the research pursues six objectives, each with a concrete deliverable, mapped to "
          "the questions in Table @{objectives}."),
    ("list", [
        "**O1:** Build a reproducible evaluation harness covering seven of the eight surveyed benchmarks, namely HaluMem, MemConflict, Memora, LongMemEval, LoCoMo, PersonaMem and MemoryAgentBench, with fixed models, prompts, seeds and a dataset manifest. STALE is treated as optional because its public repository provides generation scripts and topic seeds but no ready-to-run benchmark instances.",
        "**O2:** Design a structured memory representation recording subject, attribute, value, memory type, attribute volatility, condition, statement source, evidence type, certainty, validity interval, recording time, provenance and status.",
        "**O3:** Develop and calibrate a multi-signal reliability model using memory-validity labels derived from HaluMem, with user-level grouped validation, and evaluate it against source-only and certainty-only models on all memories and on user-sourced memories.",
        "**O4:** Develop conflict detection and reliability-gated memory revision that distinguishes true updates, unreliable contradictions and condition-dependent values, and validate the detector on labelled conflict pairs.",
        "**O5:** Develop validity- and reliability-based selective forgetting that distinguishes superseding, archiving and deletion.",
        "**O6:** Evaluate the framework against seven baselines, including a REAL-style variant built in the same pipeline, through ablation studies, statistical significance testing and computational cost analysis.",
    ]),
    ("table", "Mapping of Research Objectives to Research Questions",
        ["Objective (deliverable)", "Research questions", "Primary benchmarks"],
        [
            ["O1 Evaluation harness and manifest", "RQ1-RQ5", "All seven"],
            ["O2 Memory schema and extractor", "RQ2, RQ3", "HaluMem, LongMemEval"],
            ["O3 Calibrated reliability model", "RQ2", "HaluMem, MemConflict"],
            ["O4 Conflict detector and revision policy", "RQ1, RQ3", "HaluMem, MemConflict, LoCoMo"],
            ["O5 Forgetting lifecycle", "RQ4", "Memora, MemoryAgentBench"],
            ["O6 Comparative evaluation report", "RQ1-RQ5", "All seven"],
        ], [1.45, 0.75, 1.3], False, "objectives"),

    # ------------------------------------------------------------------ VI
    ("h1", "Proposed Methodology"),
    ("p", "This section specifies how the research questions will be answered. Each component is traced to the work it "
          "adapts; the integration of these components and the reliability-based decision policy that governs revision, "
          "retrieval and forgetting constitute the proposed framework (Fig. 1). Table @{origin} summarizes what is "
          "adopted from prior work and what is proposed."),

    # A. research design
    ("h2", "Research Design and Experimental Workflow"),
    ("p", "The research follows an experimental design-and-evaluation approach in seven steps: (1) problem identification "
          "from operation-level evidence \\cite{halumem,kcsurvey,memsurvey}; (2) literature review and gap identification "
          "(Section III); (3) framework design; (4) implementation as a memory-management layer around an unmodified LLM; "
          "(5) comparative evaluation against baseline memory systems; (6) ablation and statistical analysis; and (7) "
          "analysis of hallucination reduction, factual accuracy, consistency, personalization and computational overhead. "
          "The core research questions are tested through four hypotheses:"),
    ("list", [
        "**H1 (RQ1):** reliability-gated revision yields a lower memory-induced hallucination rate than recency-based revision and than REAL-style certainty-gated revision, at equal or higher factual accuracy.",
        "**H2 (RQ2):** a combination of reliability signals predicts memory validity better than statement source alone on all memories (H2a), and better than linguistic certainty alone on memories stated by the user, where source cannot discriminate (H2b), measured by AUROC and calibration error.",
        "**H3 (RQ3):** validity intervals and time-aware retrieval improve conflict-detection F1 and temporal question accuracy over similarity-only and recency-only retrieval.",
        "**H4 (RQ4):** validity-based forgetting reduces reliance on obsolete memories (higher FAMA) without lowering recall, compared with no forgetting and time-decay forgetting.",
    ]),
    ("p", "RQ5 is answered descriptively through the cost and scalability measurements in Section VI-I. User "
          "satisfaction is measured in a real-user memory study that checks the direction of the main effects on real conversations and is not a hypothesis."),
    ("fig", "fig_framework.png", "Proposed reliability-aware memory framework. The write path runs after each session; "
            "the read path runs for each query. Shaded components are the proposed contributions.", True),

    # B. datasets
    ("h2", "Dataset Selection, Preprocessing and Splits"),
    ("p", "Seven of the eight surveyed benchmarks are used, in three tiers (Table @{datasets}). HaluMem, MemConflict, "
          "Memora and LongMemEval form the primary suite because they directly test hallucination, conflicts, "
          "forgetting and updates; LoCoMo and PersonaMem are secondary; MemoryAgentBench is supplementary. STALE is "
          "optional because only its generation scripts are public \\cite{stale}. Large benchmarks are evaluated on "
          "fixed, stratified subsets drawn once with a recorded random seed. To keep the full study within about 24 GPU-hours "
          "on one laptop GPU, the executed subsets are: about 700 HaluMem and 600 MemConflict test questions, 300 "
          "LongMemEval questions in the oracle (evidence-only) setting, 400 LoCoMo questions (250 adversarial) and the "
          "Memora weekly timeline, with smaller PersonaMem and MemoryAgentBench samples for personalization and scaling. "
          "Full-context reading (B2), A-MEM (B6) and the long LongMemEval S and M settings are left to an extended run."),
    ("table", "Benchmark Usage, Subsets and Research Questions",
        ["Benchmark", "Tier", "Subset used", "Main purpose", "RQs"],
        [
            ["HaluMem-Medium \\cite{halumem}", "Primary", "20 users: 12 development users (4-fold grouped cross-validation), 8 locked test users", "Extraction, updating and QA hallucination; reliability labels", "RQ1, RQ2"],
            ["MemConflict \\cite{memconflict}", "Primary", "Public release: 30 users, 3,750 queries (2,946 dynamic, 360 static, 444 conditional); 6 development and 24 test users", "Conflict detection and resolution; reliability transfer", "RQ1-RQ3"],
            ["Memora \\cite{memora}", "Primary", "Weekly timeline (10 personas, 150 Qs); monthly if budget allows", "Forgetting of obsolete memories (FAMA)", "RQ4"],
            ["LongMemEval \\cite{longmemeval}", "Primary", "200 stratified Qs of the S setting; all 78 knowledge-update Qs (oracle); 50-Q sample of the M setting", "Retrieval, temporal reasoning, updates, abstention", "RQ1, RQ3, RQ5"],
            ["LoCoMo \\cite{locomo}", "Secondary", "All 10 conversations, 1,986 Qs including adversarial", "Factual QA, evidence retrieval, adversarial hallucination", "RQ1, RQ3"],
            ["PersonaMem \\cite{personamem}", "Secondary", "32K setting (589 Qs); 500-Q sample of 128K", "Personalization accuracy", "RQ1, RQ5"],
            ["MemoryAgentBench \\cite{mab}", "Suppl.", "FactConsolidation SH/MH at 6K and 32K; 64K and 262K for scaling", "Recency-based conflict resolution, scalability", "RQ4, RQ5"],
        ], [1.3, 0.7, 2.3, 2.0, 0.7], True, "datasets"),
    ("p", "Preprocessing converts every benchmark into a common session format (session identifier, timestamp, ordered "
          "user and assistant turns) and its questions into a common format (question, gold answer, question time, gold "
          "evidence identifiers, category). Timestamps are normalized to ISO 8601. LoCoMo images are replaced by their "
          "captions \\cite{locomo}, and its released category codes are mapped once (1 multi-hop, 2 temporal, 3 "
          "open-domain, 4 single-hop, 5 adversarial); adversarial questions are retained because they are the main "
          "hallucination probe, unlike prior evaluations that dropped them \\cite{mem0,memoryr1}. MemoryAgentBench "
          "FactConsolidation instructs the model that newer facts win \\cite{mab}, so it is reported as a "
          "recency-resolution test rather than a reliability test. The MemConflict public release (30 users) is larger "
          "than the 12-user set evaluated in its paper \\cite{memconflict}; all MemConflict baselines are therefore re-run "
          "on the release, and the paper's published numbers are not used for comparison."),
    ("p", "**Temporal representation.** Each question records two times that are kept separate: the time it is asked "
          "and the time it refers to, each with its granularity and its source, and neither is ever inferred from "
          "session order. The benchmarks differ, as verified on the released files. In HaluMem, sessions and turns "
          "carry timestamps to the second and questions are asked after their session, while 81.5% of questions also "
          "state a reference date in the text, such as \"as of Mar 10, 2029\". MemConflict provides session dates to the "
          "day, no turn timestamps and no dates in questions; following its paper, each question is asked immediately "
          "after the conflict-bearing session \\cite{memconflict}, a convention used only for MemConflict. Memora gives "
          "session and question dates to the day, with relative phrases such as \"this week\" or \"the last 3 months\" "
          "that are resolved against the question date. Questions are labelled current, historical or unspecified by "
          "transparent rules whose output is sampled and checked by hand; a question about a change, such as \"how did "
          "the user's residence change?\", is historical because it needs the superseded value. When no reference time "
          "can be established, it is stored as unknown rather than invented. The adapters also flag five HaluMem "
          "sessions whose start time precedes that of the previous session on the same day (kept in the released feed "
          "order), and repair 24 and drop 12 malformed assistant messages in MemConflict, recording each case."),
    ("p", "**Leakage control.** All weights, thresholds and hyperparameters are selected using only the 12 HaluMem "
          "development users, with folds formed by user so that no user's history appears in both the training and the "
          "held-out part of a fold, 6 MemConflict development users for detector prompts, and a disjoint 10% of "
          "LongMemEval questions for retrieval parameters. The 8 HaluMem test users, the 24 MemConflict test users and "
          "all other test subsets are used once, for the final evaluation. Because 8 HaluMem test users give few "
          "independent clusters, H1 is tested on a stratified confirmatory set of HaluMem, MemConflict and LongMemEval "
          "test data, about 300 independent histories, while each benchmark is still reported separately. Results "
          "report the number of independent users or conversations as well as the number of questions or records."),
    ("p", "**Data management.** A manifest records, for every dataset file, the source, release revision or commit, "
          "download date, size and SHA-256 checksum; all local files were verified byte for byte against the official "
          "releases. Licences constrain use: HaluMem is released under CC BY-NC-ND 4.0, so processed copies are not "
          "redistributed; the MemConflict repository declares no licence, so its data is used for research only and not "
          "redistributed; Memora is Apache-2.0; LongMemEval, PersonaMem and MemoryAgentBench are MIT; the LoCoMo "
          "repository declares no licence in its metadata. Preprocessing scripts record record counts before and after "
          "each step."),

    # C. memory representation
    ("h2", "Structured Memory Representation"),
    ("p", "Following atomic fact extraction in Mem0 \\cite{mem0}, temporal facts in Zep \\cite{zep} and fact-level "
          "versioning in REAL \\cite{real}, each memory is stored as a structured record (Table @{schema}). Following "
          "Zep's bi-temporal model \\cite{zep}, event time (when a fact holds) is kept separate from recording time (when "
          "the system learned it), because a correction can be recorded long after the change it reports. The schema "
          "adds statement source, evidence type, attribute volatility and lifecycle status, which existing systems do not "
          "combine. Raw turns are retained alongside the records, because LongMemEval shows that fact-only storage loses "
          "detail \\cite{longmemeval}. For example, the utterance \"I moved from Bengaluru to Hyderabad in June because I "
          "joined a new company\" yields the records residence = Hyderabad (valid from June), previous residence = "
          "Bengaluru, and relocation reason = employment, each linked to the source turn."),
    ("table", "Memory Record Schema",
        ["Field", "Description", "Origin"],
        [
            ["Subject, slot, value", "Entity, normalized attribute and value", "Mem0, REAL"],
            ["Type", "Persona, event, preference or relationship", "HaluMem"],
            ["Cardinality", "Single-valued or multi-valued slot", "REAL"],
            ["Volatility", "Static, dynamic or conditional (Section VI-E)", "MemConflict"],
            ["Condition", "Context in which a conditional value holds", "MemConflict"],
            ["Source", "Speaker: user, assistant or third party", "Proposed (from HaluMem distractors)"],
            ["Evidence type", "Explicit assertion, correction, inference, third-party report, assistant-generated", "Proposed"],
            ["Certainty", "Linguistic certainty of the statement", "REAL"],
            ["Valid-from, valid-to", "Event-time validity interval", "Zep, REAL"],
            ["Recorded-at", "Time the system learned the information", "Zep"],
            ["Provenance", "Source session and turn identifiers", "Zep, Generative Agents"],
            ["Reliability R", "Score in [0, 1] from (4)", "Proposed"],
            ["Status", "Active, disputed, unknown, superseded, archived", "Proposed"],
        ], [0.95, 1.6, 0.95], False, "schema"),

    # D. extraction + conflict detection
    ("h2", "Memory Extraction and Conflict Detection"),
    ("p", "**Extraction.** After each session, an LLM converts the session into records that follow the schema, using a "
          "JSON output format and the session timestamp to resolve relative dates such as \"last month\" \\cite{zep}. "
          "Extraction is performed once per session rather than once per turn to limit write cost \\cite{halumem}, and "
          "is evaluated separately with HaluMem's extraction recall, target precision and False Memory Resistance "
          "\\cite{halumem}."),
    ("p", "**Candidate generation.** For each new record, candidate conflicts are the existing records with the same "
          "subject and normalized slot, together with the ten nearest records by embedding similarity, restricted to "
          "overlapping validity intervals. Relation cardinality prevents false conflicts on multi-valued slots, such as "
          "a user adopting a second dog \\cite{real,memoryr1}."),
    ("p", "**Pair classification.** Each candidate pair is assigned one of seven relations: duplicate or support, "
          "additional information, temporal succession (a genuine update), contradiction, conditional coexistence, "
          "uncertain, or unrelated. Surface contradiction is not enough: \"I live in Bengaluru\" and \"I am visiting "
          "Chennai this week\" do not conflict, whereas \"I currently live in Bengaluru\" and \"I moved permanently to "
          "Chennai\" do within the same interval. A DeBERTa-v3 model \\cite{debertav3} trained on MNLI \\cite{mnli} is "
          "therefore used only as a candidate filter: pairs it scores as clearly neutral are discarded, and the remaining "
          "pairs pass structured checks on slot, cardinality and validity interval before an LLM adjudicator assigns the "
          "relation. This staged design is a proposed engineering choice motivated by Keep Me Updated, where NLI alone "
          "reached 72% on memory-update classification against 85% for a task-trained model \\cite{kmu}, and by CRAG's "
          "use of a light evaluator before expensive steps \\cite{crag}. Because DECODE found that general NLI data "
          "supervises dialogue contradiction detection less well than dialogue-specific data (77.4% against 93.2% "
          "accuracy) \\cite{decode}, the MNLI filter is compared on the development pairs with a filter fine-tuned on "
          "DECODE, and the filter with the higher conflict recall at the same discard rate is kept. Conflicts are typed as static, dynamic or "
          "conditional following MemConflict \\cite{memconflict}; same-attribute implicit conflicts follow STALE's Type I "
          "definition, and cascading (Type II) conflicts are out of scope \\cite{stale}."),
    ("p", "**Detector validation.** The detector is not assumed to work. A labelled pair set is built from MemConflict "
          "conflict instances (one pair per conflict, labelled by type), from the 3,122 HaluMem updates that link a new "
          "memory point to the memory it replaces, and from non-conflicting pairs sampled within the same users. Accuracy, "
          "macro-F1 and per-relation F1 are reported on development and test users separately, together with the share "
          "of pairs sent to the LLM adjudicator."),

    # E. reliability
    ("h2", "Multi-Signal Reliability Assessment and Calibration"),
    ("p", "A memory can be supported by the conversation and yet no longer be current, so reliability is modelled as two "
          "targets: evidence support $E$ (the conversation supports the memory) and temporal validity $V_t$ (the memory "
          "holds at the time $t$ that a query refers to). Validity depends on that time: after a user moves from Bengaluru "
          "to Chennai, \"lives in Bengaluru\" is invalid for a question about the present but valid for a question about "
          "where the user lived last year. Each record therefore receives a reliability score for a reference time $t$, "
          "equal to the estimated joint probability of the two targets:"),
    ("eq", r"R(m, t) = \hat{P}(E{=}1 \mid \mathbf{x}_m)\; \hat{P}(V_t{=}1 \mid E{=}1, \mathbf{x}_m, t)",
           "R(m,t) = P̂(E=1 | x_m) · P̂(V_t=1 | E=1, x_m, t)"),
    ("p", "Both factors are logistic models over the signal vector $\\mathbf{x}_m$; the support model is expected to rely "
          "mainly on source, certainty, corroboration and contradiction, and the validity model mainly on recency, "
          "volatility, contradiction and the position of $t$ relative to the record's validity interval. Write-side decisions "
          "(revision and forgetting) use $R(m) = R(m, t_{now})$, the score at the current time; retrieval uses the time "
          "the query refers to. $R(m)$ estimates evidence-based reliability; it does not judge the user's honesty "
          "or certify objective truth. A direct user statement is strong evidence of what the user asserted, not proof "
          "that it is true. The signals are defined operationally:"),
    ("list", [
        "$S$ (source and evidence type): one-hot encoding of speaker and evidence type, so that assistant-generated content the user never confirmed, as in HaluMem's distractors \\cite{halumem}, is separated from explicit user assertions and corrections; this adapts source trustworthiness from truth discovery \\cite{truthfinder}.",
        "$C$ (certainty): linguistic certainty of the source statement \\cite{real}, from hedging and modal cues scored by the extraction LLM on a three-level scale.",
        "$N$ (independent corroboration): the number of distinct sessions, other than the first, in which the user independently states or confirms the value. Repetitions within one session count once, and assistant turns and system-generated summaries never count, because they echo earlier content, the memory analogue of source dependence \\cite{sourcedep}.",
        "$\\Delta t$ and $\\tau_v$ (recency): time since the last independent confirmation, with a decay constant per volatility class and no decay for static attributes \\cite{memorybank}.",
        "$K$ (contradiction): the number of active records with $R \\geq 0.5$ that conflict with the record \\cite{memconflict,kcsurvey}.",
    ]),
    ("p", "**Volatility assignment.** Volatility is assigned from a fixed attribute ontology, frozen before any test data "
          "is used. Fixed-profile attributes such as name, birthplace, family background and education are static; "
          "residence, marital status, employment, health, social state and career direction are dynamic; preferences "
          "that carry an explicit context are conditional, following MemConflict's profile schema \\cite{memconflict}. "
          "Slots outside the ontology are classified by the LLM into the three classes, defaulting to dynamic when "
          "uncertain, and the agreement of this assignment with MemConflict's conflict-type labels is reported."),
    ("p", "**Training labels.** HaluMem labels each gold memory point with a source category (secondary, system or "
          "interference; a primary value is documented but unused in the Medium split), an update flag and, for each of "
          "the 3,122 updates, the original memory it replaces \\cite{halumem}. Inspection of the released data shows that "
          "interference points are distractors that the assistant mentions but the user does not confirm, and system "
          "points are preferences the user states in the opening self-introduction. These source categories describe how "
          "a memory point arose; they are not reliability labels and are never used as model inputs, which would leak the "
          "annotation into the features. Instead, the two targets are derived from the gold memories, their evidence and "
          "their update links. $E = 1$ if a record aligns with a gold memory point that the user's turns establish, and "
          "$E = 0$ if it aligns with a distractor or fails evidence verification. Validity labels are tied to a reference "
          "time rather than to the record alone. An update link closes the old memory's validity interval at the time of "
          "the updating session, so the old memory has $V_t = 0$ for reference times after that point and $V_t = 1$ for "
          "reference times inside its interval; the update does not make it invalid for historical questions. Validity "
          "training pairs are formed from each supported record and the reference times of the evaluation questions that "
          "concern its slot, which in HaluMem are mostly current-state questions asked after the session; where a "
          "question refers to an earlier period, the interval is checked against that period. The source signal $S$ is computed by our own extractor from the speaker of the "
          "supporting turns, not copied from HaluMem's source field."),
    ("p", "**Matching extracted records.** Because the labels attach to gold memory points rather than to the records our "
          "system extracts, each extracted record is aligned with the gold points by embedding similarity followed by an "
          "LLM equivalence judgment, as in HaluMem's own extraction evaluation, so that paraphrases such as \"morning work "
          "is the user's preferred schedule\" and \"the user prefers working in the morning\" align. Each record receives "
          "one of four outcomes, so that missing evidence is never treated as proof that a memory is false. **Matched** "
          "records align with a gold memory point and inherit its labels. Records without a match are verified against "
          "their source turns by the NLI model and an LLM judge. A record is **contradicted** if the source evidence "
          "explicitly conflicts with the claim; it is labelled $E = 0$ and counted as a false memory. A record is "
          "**unsupported** if no sufficient evidence supports the claim; it is labelled $E = 0$ and counted as an "
          "unsupported memory, but not as a false one. A record is **unresolved** if the evidence or the annotation is "
          "insufficient to decide, including claims that the evidence supports but the gold annotation omits, and cases "
          "where the judges disagree. Unresolved records are excluded from training and from error counts, their number "
          "is reported, and a random sample of 100 is checked by hand. Contradicted and unsupported counts are reported "
          "separately, matching the false and unsupported claim categories of Section II-C. Every record keeps its "
          "verbatim supporting turns and its matching decision (outcome, matched gold point, similarity, judging model "
          "and rationale), so that false matches and unresolved cases can be audited later."),
    ("p", "**Training and calibration protocol.** The protocol follows four rules. (1) Four-fold cross-validation operates "
          "only on the 12 development users, with three users per fold and no user's records in both the training and "
          "the held-out part of a fold. (2) Feature selection, the regularization strength of the L2-regularized logistic "
          "models and all decision thresholds are chosen within the development data, using out-of-fold performance. (3) "
          "Isotonic calibration \\cite{calibration} is fitted on the pooled out-of-fold predictions, so calibration never "
          "sees test users. (4) The complete configuration, including models, calibration maps, thresholds and prompts, is "
          "frozen and recorded before the 8 test users are evaluated, once. Because 12 development users leave substantial "
          "uncertainty, the mean and standard deviation across the four folds are reported for every development "
          "metric. The frozen model is also evaluated, without retraining, on MemConflict, whose queries are issued "
          "immediately after the conflict-bearing session \\cite{memconflict}: superseded dynamic values give $V_t = 0$ at "
          "that query time, false static mentions give $E = 0$, and condition-matched values give $E = V_t = 1$."),
    ("p", "**Evaluation.** Reliability is evaluated as a probabilistic predictor of validity, not as factual accuracy, "
          "using AUROC, Brier score, precision and recall at the operating threshold, and expected calibration error "
          "over $B$ equal-width bins \\cite{calibration}:"),
    ("eq", r"\mathrm{ECE} = \sum_{b=1}^{B} \frac{|B_b|}{n} \left| \mathrm{acc}(B_b) - \mathrm{conf}(B_b) \right|",
           "ECE = Σ_b (|B_b| / n) · |acc(B_b) − conf(B_b)|"),
    ("p", "These metrics are reported for the joint score $R(m)$ and separately for the support and validity factors, on "
          "two evaluation sets. Because HaluMem's $E = 0$ labels come mostly from assistant-mentioned distractors, "
          "statement source alone nearly reproduces the label on all memories, so beating a certainty-only model there "
          "would be trivial. H2a therefore compares the full model with a **source-only** model on all memories. H2b "
          "uses the **user-sourced subset**, memories whose supporting turns are all from the user, so that source is "
          "constant; its negatives are user statements found contradicted or unsupported by the four-outcome matching "
          "($E = 0$) and user statements superseded by a later update ($V_t = 0$). On this subset the full model is "
          "compared with a certainty-only model that mirrors REAL's confidence \\cite{real} and with the best other "
          "single-signal model. Class counts are reported, and H2b is confirmatory only if each class has at least 100 "
          "test records. H2 is supported only if both parts are."),

    # F. revision
    ("h2", "Reliability-Gated Memory Revision"),
    ("p", "Existing systems revise memory with operation sets such as PASS, REPLACE, APPEND and DELETE \\cite{kmu} or "
          "ADD, UPDATE, DELETE and NOOP \\cite{mem0,memoryr1}, invalidate older facts in favor of newer ones \\cite{zep}, "
          "keep versions non-destructively \\cite{real}, or adjudicate state at write time \\cite{stale}. In belief-revision "
          "terms these are prioritized operators, in which the new input is always accepted \\cite{agm}. The proposed "
          "policy is non-prioritized \\cite{nonprior}: whether the new input is accepted, held as disputed or rejected "
          "depends on its calibrated reliability and on the volatility of the attribute, rather than on recency alone "
          "(Table @{policy})."),
    ("table", "Reliability-Gated Revision Policy",
        ["Relation of new record n to existing record m", "Action"],
        [
            ["Duplicate or support", "Merge: update corroboration N of m"],
            ["Additional information", "Refine m; keep both provenance links"],
            [r"Temporal succession or contradiction, dynamic slot, $R(n) \geq \tau_h$", "Supersede: close the validity interval of m; m becomes superseded"],
            [r"Contradiction, static slot, $R(n) < \tau_h$", "Keep m active; store n as disputed and flag the conflict"],
            ["Conditional coexistence", "Keep both, each with its condition"],
            [r"Contradiction, $\tau_l \leq R(n) < \tau_h$, or relation uncertain", "Mark slot unknown; answers must hedge or ask the user"],
            [r"Contradiction, $R(n) < \tau_l$", "Keep m; store n as disputed with low reliability"],
            ["Report of a completed state", "Retire m and n (completed-state deletion \\cite{kmu})"],
            ["Unrelated", "Add n"],
        ], [1.9, 1.6], False, "policy"),
    ("p", "Validity intervals are stored explicitly on every record. Superseding a record closes its interval at the time "
          "of the update and changes its status; the record itself is never erased, and each change of status or "
          "interval is appended to a per-record history. For example, after a move the record \"lives in Bengaluru\" "
          "keeps the interval 2024 to May 2026 with status superseded, and \"lives in Chennai\" is active from May 2026."),
    ("p", "The thresholds $\\tau_h > \\tau_l$ are selected by the grouped cross-validation of Section VI-E to minimize the sum "
          "of update hallucination and update omission rates, and are never tuned on test users. A disputed record that "
          "later gains independent corroboration is re-scored and can supersede the earlier value, so that a genuine "
          "change of a usually static attribute is not blocked permanently. Because a conservative policy can avoid false "
          "updates by missing legitimate ones, revision is always reported with both error types: HaluMem's update "
          "accuracy, update hallucination rate and update omission rate \\cite{halumem}, LongMemEval knowledge-update "
          "accuracy \\cite{longmemeval}, and MemConflict's update-order and conflict-recognition scores \\cite{memconflict}."),

    # G. retrieval + forgetting
    ("h2", "Temporal Retrieval and Selective Forgetting"),
    ("p", "**Retrieval.** Selective retrieval is preferred over placing the whole history in context, where models use "
          "relevant evidence poorly \\cite{lostmiddle}. Candidates are retrieved by a hybrid of dense retrieval "
          "\\cite{dpr} and BM25 \\cite{zep,longmemeval,beir}. For queries with temporal expressions, an LLM extracts a time "
          "range that filters candidates, following LongMemEval's time-aware query expansion \\cite{longmemeval}. "
          "Candidates are then reranked by semantic relevance, evidence reliability and temporal applicability:"),
    ("eq", r"r(m, q, t) = \left[\lambda\, \cos(e_q, e_m) + (1-\lambda)\, \mathrm{BM25}(q, m)\right] \cdot R(m, t)^{\beta} \cdot v(m, t)",
           "r(m,q,t) = [λcos(e_q,e_m)+(1−λ)BM25(q,m)]·R(m,t)^{β}·v(m,t)"),
    ("p", "where $t$ is the time the query refers to (the current time unless the query names an earlier period), and "
          "$v(m, t)$ is 1 if the record's status and validity interval make it applicable at $t$, and 0 otherwise. Recency is not rewarded unconditionally: a newer record outranks an older one only through its "
          "validity interval and reliability. The parameters $\\lambda$ and $\\beta$ are tuned on validation data, and the "
          "reranker is compared with similarity-only and recency-only reranking. For questions about history or change, "
          "such as \"where did I live before?\", superseded and archived records are admitted and labelled as past. A "
          "premise check compares facts presupposed by the query with active records and corrects outdated premises "
          "\\cite{stale,theanine}. The answer is generated with Chain-of-Note reading over JSON-formatted memories "
          "\\cite{longmemeval}, and the system abstains when no active record supports an answer, in the spirit of "
          "CRAG's evidence gating \\cite{crag}."),
    ("p", "**Forgetting.** Three operations are distinguished. **Superseding** marks a value as no longer current while "
          "keeping it for historical questions, which preserves the context benefit reported by THEANINE "
          "\\cite{theanine}. **Archiving** removes a record from default current-state retrieval when its reliability and "
          "its usage, measured by a MemoryOS-style heat score \\cite{memoryos}, stay below thresholds for a set number of "
          "sessions; archived records remain available for historical queries. **Deletion** physically removes a record "
          "only under an explicit policy: after a retention period, or when it reports a completed transient state "
          "\\cite{kmu}. Low reliability alone never triggers deletion, because an uncertain memory may still be "
          "historically relevant. Unlike age-based decay \\cite{memorybank} or usage-based eviction \\cite{memoryos}, these "
          "decisions are governed by validity and reliability. Let $D$ be the set of records retired from current-state "
          "use (superseded, archived or deleted) and $O$ the set of records that are truly obsolete according to the "
          "benchmark traces. Forgetting precision and recall are"),
    ("eq", r"\mathrm{FP} = \frac{|D \cap O|}{|D|}, \qquad \mathrm{FR} = \frac{|D \cap O|}{|O|}",
           "FP = |D ∩ O| / |D|,    FR = |D ∩ O| / |O|"),
    ("p", "and are also reported separately for superseding and deletion. Forgetting precision is distinct from Memora's "
          "Forgetting-Aware Memory Accuracy \\cite{memora}, which scores answers rather than memory operations:"),
    ("eq", r"\mathrm{FAMA} = \max\!\left(0,\ \mathrm{MPA} - \lambda_f\,(1 - \mathrm{FAA})\right)",
           "FAMA = max(0, MPA − λ_f (1 − FAA))"),
    ("p", "where MPA is the fraction of memory-presence criteria satisfied, FAA the fraction of forgetting-absence "
          "criteria satisfied, and $\\lambda_f$ the share of forgetting criteria for the question. FAMA is computed with "
          "the criteria released with each Memora question and Memora's judging protocol, not with a substitute."),
    ("table", "Origin of Framework Components and Proposed Extensions",
        ["Component", "Adopted from", "Proposed extension"],
        [
            ["Structured memory", "Mem0, Zep, REAL", "Unified schema with source, evidence type, volatility and status"],
            ["Confidence", "REAL; truth discovery (TruthFinder, source dependence)", "Multi-signal reliability for one changing user, time-dependent, calibrated with grouped validation"],
            ["Temporal validity", "Zep, REAL", "Validity decisions conditioned on reliability"],
            ["Conflict detection", "Keep Me Updated, DECODE, MemConflict, STALE", "Staged NLI filter, structured checks, LLM adjudication"],
            ["Memory revision", "Keep Me Updated, Mem0, Memory-R1, CUPMEM; AGM and non-prioritized revision", "Reliability-gated, non-prioritized revision policy"],
            ["Forgetting", "MemoryBank, MemoryOS, THEANINE, Memora", "Validity- and reliability-based lifecycle"],
            ["Retrieval", "DPR, LongMemEval, CRAG", "Reliability- and validity-aware reranking"],
            ["Evaluation", "Benchmarks in Table @{datasets}", "Unified multi-benchmark suite"],
        ], [0.95, 1.3, 1.25], False, "origin"),

    # H. baselines, ablations, metrics
    ("h2", "Baselines, Ablation Studies and Evaluation Metrics"),
    ("p", "**Baselines.** The proposed framework is compared with seven systems: B1, the LLM without persistent memory; "
          "B2, full-context reading, reported as a reference only where the history fits in the model's context window "
          "\\cite{locomo,longmemeval}; B3, plain retrieval-augmented generation over raw conversation turns; B4, the "
          "proposed pipeline with newest-wins revision, which isolates the effect of reliability gating; B5, Mem0 "
          "\\cite{mem0}; B6, A-MEM \\cite{amem}, a structured memory system; and B7, a REAL-style variant of the proposed "
          "pipeline \\cite{real}, with certainty-only confidence, validity intervals and cardinality-aware "
          "non-destructive versioning, which isolates what multi-signal calibrated reliability adds beyond the closest "
          "published design. All systems share the same answer LLM, embedding model, prompts and retrieved-context token "
          "budget; Mem0 and A-MEM are run with the same local model through an OpenAI-compatible endpoint, and any "
          "deviation forced by an external system's interface is recorded. Where an external system is too costly to "
          "run in full \\cite{halumem}, it is evaluated on a fixed subset. Zep \\cite{zep} is attempted with the local "
          "model and reported only if it runs under the shared settings, and CUPMEM \\cite{stale} is re-implemented only "
          "if its code is released. Published results are cited for context only, because they use different models. An "
          "oracle-memory reference (O), in which the answer model reads the gold evidence, gives an upper bound for the "
          "8B reader and separates memory errors from reader errors."),
    ("p", "**Ablations.** Starting from the full framework (E1), single components are removed or replaced: E2 removes "
          "reliability scoring; E3 replaces reliability gating with newest-wins revision; E4 removes validity intervals "
          "and time-aware retrieval; E5 removes selective forgetting; and E6 replaces the staged conflict detector with "
          "LLM-only detection, to measure the cost saving of the staged pipeline. A further variant replaces "
          "validity-based forgetting with time-decay forgetting \\cite{memorybank}."),
    ("p", "**Temporal reliability ablation.** A second set of configurations separates the contribution of evidence "
          "reliability from that of temporal reasoning: T1 uses the full two-stage reliability with query-time validity; "
          "T2 uses evidence support only, without temporal validity; T3 uses the full two-stage reliability but "
          "evaluates validity only at the current time, so historical questions cannot use superseded records; and T4 "
          "replaces reliability with recency-based revision while keeping query-time validity. Comparing T1 with T2 "
          "and T3 isolates temporal reasoning, comparing T1 with T4 isolates evidence reliability, and results are "
          "reported separately for current-state and historical questions."),
    ("p", "**Metrics.** Table @{metrics} maps every required metric to its computation and benchmark. Metrics are "
          "grouped as primary quantitative metrics that test the hypotheses, secondary metrics (response coherence and "
          "exploratory user satisfaction), and efficiency metrics. Retrieval relevance is defined per benchmark, because "
          "the gold evidence differs: evidence turns in LoCoMo, evidence sessions in LongMemEval, and gold memory points in "
          "HaluMem. MemConflict questions carry no evidence links and are not used for retrieval metrics. As in "
          "heterogeneous retrieval benchmarks, where results differ widely across datasets \\cite{beir}, retrieval results are therefore reported per benchmark and never averaged across "
          "benchmarks."),
    ("table", "Evaluation Metrics, Computation and Benchmarks",
        ["Category", "Metric", "Computation", "Benchmark", "Role"],
        [
            ["Memory quality", "Retrieval precision", "Gold evidence units retrieved / units retrieved, at K = 5, 10", "LoCoMo (turns), LongMemEval (sessions), HaluMem (memory points)", "Primary"],
            ["Memory quality", "Retrieval recall", "Gold evidence units retrieved / all gold units; NDCG@K", "As above", "Primary"],
            ["Memory quality", "Memory reliability score", "AUROC, Brier, ECE (5), precision/recall at threshold, against held-out validity labels", "HaluMem test users, MemConflict", "Primary"],
            ["Memory quality", "Conflict detection accuracy", "Accuracy, macro-F1 and per-type F1 on labelled pairs; conflict-recognition and update-order scores", "MemConflict, HaluMem, FactConsolidation", "Primary"],
            ["Memory quality", "Memory revision accuracy", "Update accuracy; false updates and missed updates reported separately", "HaluMem, LongMemEval", "Primary"],
            ["Memory quality", "Selective forgetting precision", "FP and FR (7), by operation; official FAMA (8) as supporting metric", "Memora, HaluMem", "Primary"],
            ["LLM performance", "Factual accuracy", "Correct answers / answerable questions (LLM judge, checked by exact match / F1); abstention reported separately", "LoCoMo, LongMemEval, HaluMem", "Primary"],
            ["LLM performance", "Hallucination rate", "HR in (3) with stale, false and unsupported counts; claims extracted and verified by the judge; question-level ground truth from the benchmarks; judge validated on 150 answers", "HaluMem, MemConflict, LoCoMo adversarial, LongMemEval abstention", "Primary (judge-scored)"],
            ["LLM performance", "Contextual consistency", "Answers not contradicting applicable history, scored by the contradiction detector as in DECODE, validated on a manual sample", "LoCoMo", "Primary"],
            ["LLM performance", "Personalization accuracy", "Correct current-profile choices / personalization questions, by query type", "PersonaMem, LongMemEval preference", "Primary"],
            ["LLM performance", "Response coherence", "1-5 rubric (Section VI-H); LLM judge validated on a 100-response human sample", "Sampled responses", "Secondary"],
            ["LLM performance", "User satisfaction score", "Mean 1-5 rating in the real-user memory study", "Real-user study", "Secondary"],
            ["System performance", "Retrieval latency", "p50 and p95 search time, reported separately from generation time", "All", "Efficiency"],
            ["System performance", "Memory storage efficiency", "Records and bytes per 1,000 input tokens; compression ratio; tokens injected per answer", "All", "Efficiency"],
            ["System performance", "Computational overhead", "LLM calls, tokens, time and cost, separately for ingestion and queries", "All", "Efficiency"],
            ["System performance", "Scalability", "Memory size, latency, cost and accuracy versus history length, with fixed model and hardware", "FactConsolidation 6K-262K, PersonaMem 32K-128K, LongMemEval S/M", "Efficiency"],
        ], [0.9, 1.1, 2.55, 1.85, 0.7], True, "metrics"),
    ("p", "The hallucination metric adapts FActScore's atomic-claim decomposition \\cite{factscore} and evidence-based "
          "claim verification \\cite{fever}, but the knowledge source is the user's time-valid conversation evidence "
          "rather than an external corpus; it is therefore reported as memory-grounded atomic factual precision and not "
          "as FActScore. The benchmarks fix which questions probe unsupported, false and stale claims, but the decision "
          "for each claim is made by the judge, so the hallucination rate is judge-scored rather than computed directly "
          "from ground truth. The judge is validated on 150 hand-labelled answers stratified by benchmark and error "
          "type, and H1 is tested only if Cohen's kappa is at least 0.7."),
    ("p", "**Response coherence.** Responses are rated on a five-point scale: 1, incoherent or self-contradictory; 2, poorly "
          "structured with major inconsistencies; 3, understandable with some inconsistencies; 4, coherent and logically "
          "structured; 5, fully coherent, consistent and well structured. The same rubric is applied to all systems by an "
          "LLM judge \\cite{llmjudge}, and a 100-response sample is rated by two human annotators to validate the judge."),
    ("p", "**External validity.** The benchmarks are synthetic or persona-generated, so two checks use conversations "
          "not generated by an LLM. In a real-user memory study, subject to institutional ethics approval and informed "
          "consent, 12-15 participants each hold six sessions over two to three weeks with an assistant running the full "
          "framework, about their own plans, routines and preferences; all processing is local, so conversations never "
          "leave the machine. Each transcript is replayed offline into B4 and B7, so all three systems see identical "
          "input. Participants then label every stored memory, shown shuffled and without system names, as correct and "
          "current, outdated, never said or wrong, and write ten questions about their own history with true answers, "
          "including at least three about something that changed; they mark each system's answers as correct, outdated, "
          "wrong or unsupported. This gives forgetting precision, factual accuracy and hallucination rate on real "
          "conversations with the participant as ground truth, and user-satisfaction ratings on 1-5 scales for "
          "relevance to history, correctness of remembered information, personalization and overall satisfaction "
          "\\cite{memsurvey,kmu}. The study is reported with paired differences and cluster-bootstrap intervals over "
          "participants as a check on the direction of the effects, not as a confirmatory test. In addition, 100 "
          "sessions of the Multi-Session Chat corpus \\cite{msc}, written by human crowdworkers, are passed through the extractor "
          "and annotated by two people, giving extraction precision and a fabrication rate on human-written dialogue."),
    ("p", "**Model-scale check.** To test whether the conclusions depend on model size, E1, B4 and the oracle "
          "reference are re-run end to end with Qwen3-8B on 300 HaluMem test questions, and the direction and size of the "
          "differences are compared with the 4B results."),

    # I. statistics, reproducibility, cost
    ("h2", "Statistical Testing, Reproducibility and Cost Analysis"),
    ("p", "**Statistical testing.** Paired binary correctness of two systems on the same questions is compared with "
          "McNemar's test \\cite{supersede}, reporting the discordant-pair odds ratio as the effect size. Differences in "
          "metrics are reported with 95% confidence intervals from a cluster bootstrap that resamples users (HaluMem, "
          "MemConflict), personas (Memora), conversations (LoCoMo) or question histories (LongMemEval), because questions "
          "from the same history are correlated. The bootstrap uses 1,000 resamples and is increased if interval "
          "endpoints vary by more than 0.5 points across reruns. The Holm correction is applied across ablation "
          "comparisons, and results are reported per benchmark rather than as a single average. For H1, the confirmatory "
          "test is a stratified McNemar (Cochran-Mantel-Haenszel) test with benchmark as stratum over HaluMem, MemConflict "
          "and LongMemEval, and H1 is supported only if the effect points the same way on each benchmark; the minimum "
          "detectable difference on this set is estimated by simulation on development data before the freeze. For H2, a "
          "secondary cross-fitted analysis refits the numeric reliability model inside five user-grouped outer folds "
          "over all 20 HaluMem users. Agreement between the "
          "LLM judge and human annotators is measured with Cohen's kappa for binary correctness and weighted kappa for "
          "the ordinal coherence scale, because LLM judges can overestimate factual support \\cite{factscore} and show "
          "position, verbosity and self-enhancement biases, even though strong judges agree with human preferences in "
          "over 80% of cases \\cite{llmjudge}."),
    ("p", "**Models and hardware.** All models are open and run locally on one laptop with an 8 GB RTX 5060 GPU, a "
          "13th-generation Intel Core i7 HX processor and 16 GB of RAM. Qwen3-4B (4-bit) is the answer and write-path "
          "model; Gemma-3-4B (4-bit), from a different model family, is the judge, which avoids self-grading "
          "bias \\cite{supersede,llmjudge}; Phi-4-mini is a second judge used only to check agreement. LLMs are used only for semantic steps (extraction, ambiguous conflicts, answering and judging what deterministic scoring cannot decide); temporal logic, reliability scoring, revision, retrieval and forgetting are deterministic code. Only one LLM is "
          "loaded at a time, so generation and judging run as separate phases over a shared call cache."),
    ("p", "**Reproducibility.** Model files, quantization and server versions are pinned, generation uses temperature 0, every LLM call is cached, and "
          "configurations, prompts, subset identifiers and random seeds are versioned with the code and the dataset "
          "manifest. Memory stores are built once per write configuration and reused for read-side ablations."),
    ("p", "**Cost and scalability.** For every system the harness logs search latency and end-to-end latency (p50, p95), "
          "LLM calls, input and output tokens per write and per query, write time per session, and the number and size "
          "of stored records. Scalability (RQ5) is measured as the growth of these quantities and of accuracy with "
          "history length, with model and hardware fixed: 6K to 262K tokens in FactConsolidation \\cite{mab}, 32K to 128K "
          "tokens in PersonaMem \\cite{personamem} and the S to M settings of LongMemEval \\cite{longmemeval}. Ingestion "
          "cost is reported separately from query cost because writing dominates the cost of existing systems "
          "\\cite{halumem,memconflict}. Because all models are local, cost is measured in GPU-hours. Conflicts are "
          "adjudicated once and shared by all revision policies, every LLM call is cached by prompt, and tuning uses "
          "write-side and retrieval metrics that need no answering, so the executed study fits in about 24 GPU-hours "
          "on fixed benchmark subsets; a pilot replaces this estimate with measured values before the full run."),

    ("h1", "Results and Discussion"),
    ("p", "The study was executed with Qwen3-4B (extraction, adjudication, answering) and Gemma-3-4B (judge) on a single "
          "8 GB laptop GPU within a 10-hour budget. The main comparison used 1,000 questions: 350 from the 8 locked HaluMem "
          "test users, 250 from the 24 MemConflict test users, 150 from LongMemEval, 150 from LoCoMo and 100 from Memora; "
          "ablations used 300 of them. Thresholds were tuned on development users only (tau_h = 0.9, tau_l = 0.2)."),
    ("table", "Main Results per Benchmark (Accuracy / Hallucination Rate)",
        ["Benchmark", "B1 no memory", "B3 raw RAG", "B4 newest-wins", "B7 REAL-style", "E1 proposed", "O oracle"],
        [
            ["HaluMem (350)", "0.263 / 0.000", "0.694 / 0.006", "0.671 / 0.011", "0.669 / 0.017", "0.666 / 0.011", "0.760 / 0.000"],
            ["MemConflict (250)", "0.000 / 0.000", "0.460 / 0.040", "0.432 / 0.060", "0.408 / 0.068", "0.464 / 0.064", "-"],
            ["LongMemEval (150)", "0.127 / 0.000", "0.527 / 0.027", "0.407 / 0.013", "0.367 / 0.020", "0.400 / 0.013", "0.633 / 0.027"],
            ["LoCoMo (150)", "0.647 / 0.000", "0.667 / 0.147", "0.693 / 0.067", "0.647 / 0.080", "0.693 / 0.067", "0.797 / 0.095"],
            ["Memora (100, FAMA)", "0.142 / 0.040", "0.349 / 0.260", "0.246 / 0.340", "0.277 / 0.350", "0.242 / 0.350", "-"],
        ], [1.15, 0.85, 0.85, 0.85, 0.85, 0.85, 0.85], True, "results"),
    ("p", "**H1.** At the answer level, reliability-gated revision did not reduce hallucination relative to newest-wins "
          "revision: the stratified test over HaluMem, MemConflict and LongMemEval found 2 answers in which E1 hallucinated "
          "less and 3 in which it hallucinated more (p = 0.81). Against the REAL-style baseline the direction favoured E1 "
          "(12 vs. 8 discordant answers, p = 0.25), and E1 was more accurate on MemConflict (+5.6 points, 95% CI "
          "[+1.5, +9.7]) and LoCoMo (+4.7 points, [+0.8, +8.3]); against B4 it was more accurate on MemConflict "
          "(+3.2 points, [+0.4, +6.1]). At the memory level the gate worked as intended: on the HaluMem test users the "
          "false-update rate was 0.069 for E1 against 0.101 for B4 and E2 and 0.119 for B7, at similar update accuracy. "
          "The two levels disagree because 85% of E1's answer prompts were identical to B4's, the 4B reader abstained on "
          "about half of the HaluMem questions, and answer-level hallucination was rare for every system."),
    ("p", "**H2.** The multi-signal reliability model was supported on the 8 test users: AUROC 0.655 against 0.608 for "
          "statement source alone (+0.047, [+0.027, +0.067]); on user-sourced memories, where source cannot discriminate, "
          "the validity model reached 0.743 against 0.523 for linguistic certainty alone (+0.222, [+0.152, +0.288]), with "
          "expected calibration error 0.011 after isotonic calibration."),
    ("p", "**H3 and H4.** Removing validity intervals (E4) or restricting validity to the current time (T3) did not change "
          "accuracy on temporal and update questions (0.423 vs. 0.413 and 0.402). On Memora, validity-based forgetting "
          "matched no forgetting (FAMA 0.208) and was below time-decay forgetting (0.247), but time decay reduced accuracy "
          "on the other benchmarks from 0.538 to 0.350. Neither hypothesis was supported."),
    ("p", "**Conflict detection and cost.** On 750 labelled pairs, an LLM-only detector reached binary conflict F1 0.913, the "
          "staged detector 0.785 with 64% of the LLM calls, and NLI alone 0.725. Extraction recalled 43% of HaluMem's gold "
          "memories with 66% target precision and resisted 82% of planted distractors. Extraction dominated computation "
          "(about 45% of LLM time), followed by answering and pair adjudication; retrieval took 1.8 ms (median)."),
    ("p", "**Limitations.** The study used 4B models, reduced question samples and a single judge that has not yet been "
          "validated against human labels; Mem0, A-MEM, full-context reading, the model-size check and the real-user study "
          "were not run within the time budget. Extraction recall (0.43) bounds every memory-based system: the oracle "
          "condition shows the reader alone reaches 0.76 on HaluMem."),
    ("h1", "Conclusion"),
    ("p", "This work operationalized memory reliability for conversational agents as calibrated, time-aware truth "
          "discovery and used it to gate memory revision. The reliability score itself was predictive and well calibrated, "
          "and gating cut false memory overwrites by about a third; with a 4B reader, however, these gains in the memory "
          "store rarely changed the final answers, and validity-based retrieval and forgetting did not outperform simpler "
          "alternatives. The results suggest that the bottleneck for small local models lies in extraction recall and in "
          "the reader, and that reliability-aware revision should be evaluated where answers depend more directly on "
          "conflicting memories. Validating the judge with human labels, larger readers and the real-user study are the "
          "next steps."),
]

# IEEE reference entries, keyed by citation key. Numbering is assigned by order of first citation.
REFS = {
    "memsurvey": 'Z. Zhang et al., "A survey on the memory mechanism of large language model-based agents," ACM Trans. Inf. Syst., 2025, doi: 10.1145/3748302.',
    "memgpt": 'C. Packer et al., "MemGPT: Towards LLMs as operating systems," arXiv preprint arXiv:2310.08560, 2023.',
    "memorybank": 'W. Zhong, L. Guo, Q. Gao, H. Ye, and Y. Wang, "MemoryBank: Enhancing large language models with long-term memory," in Proc. AAAI Conf. Artif. Intell., vol. 38, 2024.',
    "amem": 'W. Xu, Z. Liang, K. Mei, H. Gao, J. Tan, and Y. Zhang, "A-Mem: Agentic memory for LLM agents," in Proc. Adv. Neural Inf. Process. Syst. (NeurIPS), 2025.',
    "mem0": 'P. Chhikara, D. Khant, S. Aryan, T. Singh, and D. Yadav, "Mem0: Building production-ready AI agents with scalable long-term memory," arXiv preprint arXiv:2504.19413, 2025.',
    "zep": 'P. Rasmussen, P. Paliychuk, T. Beauvais, J. Ryan, and D. Chalef, "Zep: A temporal knowledge graph architecture for agent memory," arXiv preprint arXiv:2501.13956, 2025.',
    "memoryos": 'J. Kang, M. Ji, Z. Zhao, and T. Bai, "Memory OS of AI agent," arXiv preprint arXiv:2506.06326, 2025.',
    "lostmiddle": 'N. F. Liu et al., "Lost in the middle: How language models use long contexts," Trans. Assoc. Comput. Linguistics, vol. 12, pp. 157-173, 2024.',
    "halumem": 'D. Chen et al., "HaluMem: Evaluating hallucinations in memory systems of agents," arXiv preprint arXiv:2511.03506, 2026.',
    "longmemeval": 'D. Wu, H. Wang, W. Yu, Y. Zhang, K.-W. Chang, and D. Yu, "LongMemEval: Benchmarking chat assistants on long-term interactive memory," in Proc. Int. Conf. Learn. Represent. (ICLR), 2025.',
    "locomo": 'A. Maharana, D.-H. Lee, S. Tulyakov, M. Bansal, F. Barbieri, and Y. Fang, "Evaluating very long-term conversational memory of LLM agents," in Proc. 62nd Annu. Meeting Assoc. Comput. Linguistics (ACL), 2024.',
    "memconflict": 'Z. Tao et al., "MemConflict: Evaluating long-term memory systems under memory conflicts," arXiv preprint arXiv:2605.20926, 2026.',
    "memora": 'M. N. Uddin, K. Shubham, E. Blanco, C. Baral, and G. Wang, "From recall to forgetting: Benchmarking long-term memory for personalized agents," in Findings Assoc. Comput. Linguistics: ACL 2026, 2026, pp. 26814-26841.',
    "mab": 'Y. Hu, Y. Wang, and J. McAuley, "Evaluating memory in LLM agents via incremental multi-turn interactions," in Proc. Int. Conf. Learn. Represent. (ICLR), 2026.',
    "stale": 'H. Chao, Y. Bai, R. Sheng, T. Li, and Y. Sun, "STALE: Can LLM agents know when their memories are no longer valid?" arXiv preprint arXiv:2605.06527, 2026.',
    "kmu": 'S. Bae et al., "Keep me updated! Memory management in long-term conversations," in Findings Assoc. Comput. Linguistics: EMNLP, 2022.',
    "memoryr1": 'S. Yan et al., "Memory-R1: Enhancing large language model agents to manage and utilize memories via reinforcement learning," in Proc. 64th Annu. Meeting Assoc. Comput. Linguistics (ACL), 2026, pp. 12805-12825.',
    "real": 'K. Lu, L. Chen, G. Jiang, Z. Qin, Y. Liu, and W. Zhang, "REAL: A reasoning-enhanced graph framework for long-term memory management of LLMs," arXiv preprint arXiv:2606.10694, 2026.',
    "genagents": 'J. S. Park, J. C. O\'Brien, C. J. Cai, M. R. Morris, P. Liang, and M. S. Bernstein, "Generative agents: Interactive simulacra of human behavior," in Proc. 36th Annu. ACM Symp. User Interface Softw. Technol. (UIST), 2023.',
    "supersede": 'V. Patel, "Supersede: Diagnosing and training the memory-update gap in LLM agents," arXiv preprint arXiv:2606.27472, 2026.',
    "theanine": 'K. T. Ong et al., "Towards lifelong dialogue agents via timeline-based memory management," in Proc. Conf. North Amer. Chapter Assoc. Comput. Linguistics (NAACL), 2025.',
    "factscore": 'S. Min et al., "FActScore: Fine-grained atomic evaluation of factual precision in long form text generation," in Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP), 2023.',
    "personamem": 'B. Jiang et al., "Know me, respond to me: Benchmarking LLMs for dynamic user profiling and personalized responses at scale," in Proc. Conf. Lang. Model. (COLM), 2025.',
    "kcsurvey": 'R. Xu et al., "Knowledge conflicts for LLMs: A survey," in Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP), 2024.',
    "fever": 'J. Thorne, A. Vlachos, C. Christodoulopoulos, and A. Mittal, "FEVER: A large-scale dataset for fact extraction and VERification," in Proc. Conf. North Amer. Chapter Assoc. Comput. Linguistics (NAACL-HLT), 2018, pp. 809-819.',
    "crag": 'S.-Q. Yan, J.-C. Gu, Y. Zhu, and Z.-H. Ling, "Corrective retrieval augmented generation," arXiv preprint arXiv:2401.15884, 2024.',
    "debertav3": 'P. He, J. Gao, and W. Chen, "DeBERTaV3: Improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing," in Proc. Int. Conf. Learn. Represent. (ICLR), 2023.',
    "mnli": 'A. Williams, N. Nangia, and S. R. Bowman, "A broad-coverage challenge corpus for sentence understanding through inference," in Proc. Conf. North Amer. Chapter Assoc. Comput. Linguistics (NAACL-HLT), 2018, pp. 1112-1122.',
    "calibration": 'C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, "On calibration of modern neural networks," in Proc. 34th Int. Conf. Mach. Learn. (ICML), 2017, pp. 1321-1330.',
    "dpr": 'V. Karpukhin et al., "Dense passage retrieval for open-domain question answering," in Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP), 2020, pp. 6769-6781.',
    "beir": 'N. Thakur, N. Reimers, A. Rücklé, A. Srivastava, and I. Gurevych, "BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models," in Proc. NeurIPS Datasets Benchmarks Track, 2021.',
    "dnli": 'S. Welleck, J. Weston, A. Szlam, and K. Cho, "Dialogue natural language inference," in Proc. 57th Annu. Meeting Assoc. Comput. Linguistics (ACL), 2019, pp. 3731-3741.',
    "decode": 'Y. Nie, M. Williamson, M. Bansal, D. Kiela, and J. Weston, "I like fish, especially dolphins: Addressing contradictions in dialogue modeling," in Proc. 59th Annu. Meeting Assoc. Comput. Linguistics and 11th Int. Joint Conf. Natural Lang. Process. (ACL-IJCNLP), 2021, pp. 1699-1713.',
    "halsurvey": 'Z. Ji et al., "Survey of hallucination in natural language generation," ACM Comput. Surv., vol. 55, no. 12, pp. 1-38, 2023, doi: 10.1145/3571730.',
    "llmhalsurvey": 'L. Huang et al., "A survey on hallucination in large language models: Principles, taxonomy, challenges, and open questions," ACM Trans. Inf. Syst., vol. 43, no. 2, pp. 1-55, 2025, doi: 10.1145/3703155.',
    "truthfinder": 'X. Yin, J. Han, and P. S. Yu, "Truth discovery with multiple conflicting information providers on the web," in Proc. 13th ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining (KDD), 2007, pp. 1048-1052, doi: 10.1145/1281192.1281309.',
    "sourcedep": 'X. L. Dong, L. Berti-Equille, and D. Srivastava, "Integrating conflicting data: The role of source dependence," Proc. VLDB Endow., vol. 2, no. 1, pp. 550-561, 2009, doi: 10.14778/1687627.1687690.',
    "tdsurvey": 'Y. Li, J. Gao, C. Meng, Q. Li, L. Su, B. Zhao, W. Fan, and J. Han, "A survey on truth discovery," ACM SIGKDD Explor. Newsl., vol. 17, no. 2, pp. 1-16, 2016, doi: 10.1145/2897350.2897352.',
    "agm": 'C. E. Alchourrón, P. Gärdenfors, and D. Makinson, "On the logic of theory change: Partial meet contraction and revision functions," J. Symbolic Logic, vol. 50, no. 2, pp. 510-530, 1985, doi: 10.2307/2274239.',
    "nonprior": 'S. O. Hansson, "A survey of non-prioritized belief revision," Erkenntnis, vol. 50, no. 2-3, pp. 413-427, 1999, doi: 10.1023/A:1005534223776.',
    "msc": 'J. Xu, A. Szlam, and J. Weston, "Beyond goldfish memory: Long-term open-domain conversation," in Proc. 60th Annu. Meeting Assoc. Comput. Linguistics (ACL), 2022, pp. 5180-5197, doi: 10.18653/v1/2022.acl-long.356.',
    "llmjudge": 'L. Zheng et al., "Judging LLM-as-a-judge with MT-Bench and Chatbot Arena," in Proc. Adv. Neural Inf. Process. Syst. (NeurIPS) Datasets Benchmarks Track, vol. 36, 2023, pp. 46595-46623.',
}

# Reference-list order. "relevance": grouped from most to least relevant, chronological within each group
# (the survey subsections of Section III follow the same groups). "citation": standard IEEE order of first citation.
REF_ORDER = "relevance"
REF_GROUPS = [
    ("Core: benchmarks for memory hallucination, conflicts and forgetting",
     ["locomo", "longmemeval", "personamem", "mab", "halumem", "memora", "stale", "memconflict"]),
    ("Core: memory revision and temporal validity",
     ["kmu", "zep", "mem0", "theanine", "memoryr1", "real", "supersede"]),
    ("Strong support: contradiction detection and knowledge conflicts",
     ["dnli", "decode", "kcsurvey"]),
    ("Strong support: hallucination taxonomy and evaluation",
     ["fever", "halsurvey", "factscore", "crag", "llmhalsurvey"]),
    ("Background: memory architectures and long-context use",
     ["genagents", "memgpt", "memorybank", "lostmiddle", "memoryos", "memsurvey", "amem"]),
    ("Methodology: models, retrieval, calibration and evaluation",
     ["calibration", "mnli", "dpr", "beir", "debertav3", "llmjudge"]),
    # Added after the audit (Research Documents/10_Audit_and_Roadmap.md); listed last so that [1]-[36] keep their numbers.
    ("Strong support: truth discovery and belief revision",
     ["truthfinder", "sourcedep", "tdsurvey", "agm", "nonprior"]),
    ("Methodology: human-written evaluation data (added after the audit)",
     ["msc"]),
]
