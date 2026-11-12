# Title

## Final title

**Toward Reliability-Aware Long-Term Conversational Memory for Reducing Memory-Induced Hallucinations in Large Language Models**

- **Short title (running head):** Reliability-Aware Conversational Memory
- **Project type:** M.Tech term project (research and implementation)
- **Keywords:** large language models, long-term memory, hallucination, conversational agents, knowledge conflicts, conflict detection, temporal reasoning, memory revision, selective forgetting, calibration, personalization

## What the title commits to

| Part of the title | Meaning in this project | Where it is delivered |
| --- | --- | --- |
| Reliability-aware | Every stored memory carries a calibrated reliability score built from several evidence signals (source, certainty, corroboration, recency, contradiction) | Methodology Section 6 (reliability model), Objective O3 |
| Long-term conversational memory | An external memory that persists across sessions with one user and is written after each session | Methodology Sections 3-4 (architecture, schema) |
| Reducing memory-induced hallucinations | The main outcome is a lower rate of answers that contain stale, false or unsupported claims traced to stored memories | Hypothesis H1, hallucination-rate metric |
| In large language models | The framework is a memory-management layer around an unmodified LLM, not a new model | Methodology Section 3 |

## Why "Toward"

The project builds and evaluates a framework on public benchmarks with open models on one consumer GPU. It does not claim a complete solution: implicit cascading conflicts (STALE Type II) are out of scope, and real-user evidence comes from a small real-user memory study rather than a deployment. "Toward" states this scope honestly.

## Main objectives, stated in one line each

1. **Conflict detection:** detect and type conflicting memories (dynamic update, false later statement, condition-dependent value) more accurately than recency-based systems.
2. **Hallucination rate:** reduce the share of answers containing stale, false or unsupported claims without lowering factual accuracy.
