# Research Document Set: Index

**Project:** Toward Reliability-Aware Long-Term Conversational Memory for Reducing Memory-Induced Hallucinations in Large Language Models

**Main objectives:** conflict detection and hallucination rate.

Each document is provided as Markdown (`.md`, source) and Word (`.docx`).

| No. | File | Contents |
| --- | --- | --- |
| 01 | Title | Final title, short title, keywords, what the title commits to |
| 02 | Requirements | 7 functional and 6 non-functional requirements; the 16 required metrics with computation, ground truth and status (12 full, 1 anchored and judge-scored, 2 proxy, 1 pilot); traceability matrix |
| 03 | Literature Survey | 35 surveyed works in 6 relevance groups (including truth discovery and belief revision), chronological within groups, plus 6 methodology works; benchmark, system and closest-system comparison tables |
| 04 | Research Gaps | Gaps G1-G7 with evidence, and their mapping to questions and objectives |
| 05 | Research Questions | RQ1-RQ5 with gaps, metrics and benchmarks |
| 06 | Research Objectives | O1-O6 with deliverables and completion criteria |
| 07 | Research Hypotheses | H1-H4 with null hypotheses, metrics, comparisons, tests and decision rules; H2 split into H2a (vs. source-only) and H2b (user-sourced subset) |
| 08 | Research Methodology | Architecture, components, pseudocode, schema, reliability model, revision policy, retrieval, forgetting, datasets, seven baselines, ablations, how each of the 16 metrics is satisfied, statistics, local compute stack, GPU-time estimate, gated plan, risks |
| 09 | References | 42 references in IEEE style ([1]-[36] most to least relevant; [37]-[42] added after the audit: truth discovery, belief revision, MSC), with matching PDF file names ([40], [41] paywalled) |
| 10 | Audit and Roadmap | Independent audit (76/100 at audit, about 95/100 for the full design after all fixes, about 89/100 for the 24-hour execution), issues and how each was resolved, feasibility verdict |

## Related folders

| Folder | Contents |
| --- | --- |
| `References/` | The reference PDFs, named `NN_FirstAuthor_Title.pdf` in the same order as `09_References.md` ([40] and [41] are paywalled and have no PDF); ACL Anthology citation records in `_citation_records/` |
| `Datasets/` | The 7 final selected datasets, verified against official releases (`SELECTED_DATASETS.md`, `DATASET_MANIFEST.md`) |
| `Datasets (not selected)/` | MSC and PerLTQA, considered and not used |
| `Paper/` | IEEE paper (Word, PDF, LaTeX) and the Springer Nature version (`Paper/Springer/`) |
| `Experiments/` | Experiment log with freeze record |
| `FDM_Memory_Reliability.ipynb` | The single implementation notebook (`08_Research_Methodology.md` Section 16); heavy files (cache, Parquet, stores, results) live in `C:\fdm_work\`, outside OneDrive |

## Consistency

The title, research questions, objectives, hypotheses, gaps and reference numbers in these documents are the same as in the paper. Reference numbers [n] are identical across the paper, `09_References.md` and the PDF file names.
