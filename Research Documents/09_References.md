# References

42 references in IEEE style. References [1]-[36] are ordered from most to least relevant: grouped by relevance (core, strong support, background, methodology) and chronological within each group. References [37]-[41] (truth discovery and belief revision, strong support) and [42] (MSC, human-written evaluation data) were added after the audit in `10_Audit_and_Roadmap.md`; they are listed last so that the numbers of [1]-[36] and their PDF file names stay unchanged. The numbers are the same as in the paper (`Paper/IEEE_Paper_Memory_Hallucination.*`, `Paper/Springer/sn-article.tex`) and as the PDF file names in `References/` (format `NN_FirstAuthor_Title.pdf`). BibTeX entries are in `Paper/Springer/sn-bibliography.bib`; official citation records downloaded from the ACL Anthology are in `References/_citation_records/`.

The PDFs of [1]-[36] were downloaded from official sources (publisher, ACL Anthology, arXiv, conference proceedings), and titles, authors, venues, pages and DOIs were checked against the PDFs, Crossref or the ACL Anthology. References [37]-[41] were checked against their Crossref records (authors, title, venue, volume, issue, pages, year) on 2026-11-12. The PDFs of [37] and [38] come from the authors' own pages and that of [39] from arXiv (the preprint of the published article); [40] and [41] are paywalled (Cambridge University Press, Springer) and have no legal free copy, so they must be obtained through institutional access. [42] was checked against Crossref and its ACL Anthology record (in `_citation_records/`), and its PDF comes from the ACL Anthology.

## Core: benchmarks for memory hallucination, conflicts and forgetting

| No. | Reference | PDF |
| --- | --- | --- |
| [1] | A. Maharana, D.-H. Lee, S. Tulyakov, M. Bansal, F. Barbieri, and Y. Fang, "Evaluating very long-term conversational memory of LLM agents," in Proc. 62nd Annu. Meeting Assoc. Comput. Linguistics (ACL), 2024. | `01_Maharana_Evaluating very long-term conversational memory of LLM agents.pdf` |
| [2] | D. Wu, H. Wang, W. Yu, Y. Zhang, K.-W. Chang, and D. Yu, "LongMemEval: Benchmarking chat assistants on long-term interactive memory," in Proc. Int. Conf. Learn. Represent. (ICLR), 2025. | `02_Wu_LongMemEval - Benchmarking chat assistants on long-term interactive memory.pdf` |
| [3] | B. Jiang et al., "Know me, respond to me: Benchmarking LLMs for dynamic user profiling and personalized responses at scale," in Proc. Conf. Lang. Model. (COLM), 2025. | `03_Jiang_Know me, respond to me - Benchmarking LLMs for dynamic user profiling and personalized responses at scale.pdf` |
| [4] | Y. Hu, Y. Wang, and J. McAuley, "Evaluating memory in LLM agents via incremental multi-turn interactions," in Proc. Int. Conf. Learn. Represent. (ICLR), 2026. | `04_Hu_Evaluating memory in LLM agents via incremental multi-turn interactions.pdf` |
| [5] | D. Chen et al., "HaluMem: Evaluating hallucinations in memory systems of agents," arXiv preprint arXiv:2511.03506, 2026. | `05_Chen_HaluMem - Evaluating hallucinations in memory systems of agents.pdf` |
| [6] | M. N. Uddin, K. Shubham, E. Blanco, C. Baral, and G. Wang, "From recall to forgetting: Benchmarking long-term memory for personalized agents," in Findings Assoc. Comput. Linguistics: ACL 2026, 2026, pp. 26814-26841. | `06_Uddin_From recall to forgetting - Benchmarking long-term memory for personalized agents.pdf` |
| [7] | H. Chao, Y. Bai, R. Sheng, T. Li, and Y. Sun, "STALE: Can LLM agents know when their memories are no longer valid?" arXiv preprint arXiv:2605.06527, 2026. | `07_Chao_STALE - Can LLM agents know when their memories are no longer valid.pdf` |
| [8] | Z. Tao et al., "MemConflict: Evaluating long-term memory systems under memory conflicts," arXiv preprint arXiv:2605.20926, 2026. | `08_Tao_MemConflict - Evaluating long-term memory systems under memory conflicts.pdf` |

## Core: memory revision and temporal validity

| No. | Reference | PDF |
| --- | --- | --- |
| [9] | S. Bae et al., "Keep me updated! Memory management in long-term conversations," in Findings Assoc. Comput. Linguistics: EMNLP, 2022. | `09_Bae_Keep me updated - Memory management in long-term conversations.pdf` |
| [10] | P. Rasmussen, P. Paliychuk, T. Beauvais, J. Ryan, and D. Chalef, "Zep: A temporal knowledge graph architecture for agent memory," arXiv preprint arXiv:2501.13956, 2025. | `10_Rasmussen_Zep - A temporal knowledge graph architecture for agent memory.pdf` |
| [11] | P. Chhikara, D. Khant, S. Aryan, T. Singh, and D. Yadav, "Mem0: Building production-ready AI agents with scalable long-term memory," arXiv preprint arXiv:2504.19413, 2025. | `11_Chhikara_Mem0 - Building production-ready AI agents with scalable long-term memory.pdf` |
| [12] | K. T. Ong et al., "Towards lifelong dialogue agents via timeline-based memory management," in Proc. Conf. North Amer. Chapter Assoc. Comput. Linguistics (NAACL), 2025. | `12_Ong_Towards lifelong dialogue agents via timeline-based memory management.pdf` |
| [13] | S. Yan et al., "Memory-R1: Enhancing large language model agents to manage and utilize memories via reinforcement learning," in Proc. 64th Annu. Meeting Assoc. Comput. Linguistics (ACL), 2026, pp. 12805-12825. | `13_Yan_Memory-R1 - Enhancing LLM agents to manage and utilize memories via reinforcement learning.pdf` |
| [14] | K. Lu, L. Chen, G. Jiang, Z. Qin, Y. Liu, and W. Zhang, "REAL: A reasoning-enhanced graph framework for long-term memory management of LLMs," arXiv preprint arXiv:2606.10694, 2026. | `14_Lu_REAL - A reasoning-enhanced graph framework for long-term memory management of LLMs.pdf` |
| [15] | V. Patel, "Supersede: Diagnosing and training the memory-update gap in LLM agents," arXiv preprint arXiv:2606.27472, 2026. | `15_Patel_Supersede - Diagnosing and training the memory-update gap in LLM agents.pdf` |

## Strong support: contradiction detection and knowledge conflicts

| No. | Reference | PDF |
| --- | --- | --- |
| [16] | S. Welleck, J. Weston, A. Szlam, and K. Cho, "Dialogue natural language inference," in Proc. 57th Annu. Meeting Assoc. Comput. Linguistics (ACL), 2019, pp. 3731-3741. | `16_Welleck_Dialogue natural language inference.pdf` |
| [17] | Y. Nie, M. Williamson, M. Bansal, D. Kiela, and J. Weston, "I like fish, especially dolphins: Addressing contradictions in dialogue modeling," in Proc. 59th Annu. Meeting Assoc. Comput. Linguistics and 11th Int. Joint Conf. Natural Lang. Process. (ACL-IJCNLP), 2021, pp. 1699-1713. | `17_Nie_I like fish, especially dolphins - Addressing contradictions in dialogue modeling (DECODE).pdf` |
| [18] | R. Xu et al., "Knowledge conflicts for LLMs: A survey," in Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP), 2024. | `18_Xu_Knowledge conflicts for LLMs - A survey.pdf` |

## Strong support: hallucination taxonomy and evaluation

| No. | Reference | PDF |
| --- | --- | --- |
| [19] | J. Thorne, A. Vlachos, C. Christodoulopoulos, and A. Mittal, "FEVER: A large-scale dataset for fact extraction and VERification," in Proc. Conf. North Amer. Chapter Assoc. Comput. Linguistics (NAACL-HLT), 2018, pp. 809-819. | `19_Thorne_FEVER - A large-scale dataset for fact extraction and verification.pdf` |
| [20] | Z. Ji et al., "Survey of hallucination in natural language generation," ACM Comput. Surv., vol. 55, no. 12, pp. 1-38, 2023, doi: 10.1145/3571730. | `20_Ji_Survey of hallucination in natural language generation.pdf` |
| [21] | S. Min et al., "FActScore: Fine-grained atomic evaluation of factual precision in long form text generation," in Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP), 2023. | `21_Min_FActScore - Fine-grained atomic evaluation of factual precision in long form text generation.pdf` |
| [22] | S.-Q. Yan, J.-C. Gu, Y. Zhu, and Z.-H. Ling, "Corrective retrieval augmented generation," arXiv preprint arXiv:2401.15884, 2024. | `22_Yan_Corrective retrieval augmented generation.pdf` |
| [23] | L. Huang et al., "A survey on hallucination in large language models: Principles, taxonomy, challenges, and open questions," ACM Trans. Inf. Syst., vol. 43, no. 2, pp. 1-55, 2025, doi: 10.1145/3703155. | `23_Huang_A survey on hallucination in large language models.pdf` |

## Background: memory architectures and long-context use

| No. | Reference | PDF |
| --- | --- | --- |
| [24] | J. S. Park, J. C. O'Brien, C. J. Cai, M. R. Morris, P. Liang, and M. S. Bernstein, "Generative agents: Interactive simulacra of human behavior," in Proc. 36th Annu. ACM Symp. User Interface Softw. Technol. (UIST), 2023. | `24_Park_Generative agents - Interactive simulacra of human behavior.pdf` |
| [25] | C. Packer et al., "MemGPT: Towards LLMs as operating systems," arXiv preprint arXiv:2310.08560, 2023. | `25_Packer_MemGPT - Towards LLMs as operating systems.pdf` |
| [26] | W. Zhong, L. Guo, Q. Gao, H. Ye, and Y. Wang, "MemoryBank: Enhancing large language models with long-term memory," in Proc. AAAI Conf. Artif. Intell., vol. 38, 2024. | `26_Zhong_MemoryBank - Enhancing large language models with long-term memory.pdf` |
| [27] | N. F. Liu et al., "Lost in the middle: How language models use long contexts," Trans. Assoc. Comput. Linguistics, vol. 12, pp. 157-173, 2024. | `27_Liu_Lost in the middle - How language models use long contexts.pdf` |
| [28] | J. Kang, M. Ji, Z. Zhao, and T. Bai, "Memory OS of AI agent," arXiv preprint arXiv:2506.06326, 2025. | `28_Kang_Memory OS of AI agent.pdf` |
| [29] | Z. Zhang et al., "A survey on the memory mechanism of large language model-based agents," ACM Trans. Inf. Syst., 2025, doi: 10.1145/3748302. | `29_Zhang_A survey on the memory mechanism of large language model-based agents.pdf` |
| [30] | W. Xu, Z. Liang, K. Mei, H. Gao, J. Tan, and Y. Zhang, "A-Mem: Agentic memory for LLM agents," in Proc. Adv. Neural Inf. Process. Syst. (NeurIPS), 2025. | `30_Xu_A-Mem - Agentic memory for LLM agents.pdf` |

## Methodology: models, retrieval, calibration and evaluation

| No. | Reference | PDF |
| --- | --- | --- |
| [31] | C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, "On calibration of modern neural networks," in Proc. 34th Int. Conf. Mach. Learn. (ICML), 2017, pp. 1321-1330. | `31_Guo_On calibration of modern neural networks.pdf` |
| [32] | A. Williams, N. Nangia, and S. R. Bowman, "A broad-coverage challenge corpus for sentence understanding through inference," in Proc. Conf. North Amer. Chapter Assoc. Comput. Linguistics (NAACL-HLT), 2018, pp. 1112-1122. | `32_Williams_A broad-coverage challenge corpus for sentence understanding through inference (MNLI).pdf` |
| [33] | V. Karpukhin et al., "Dense passage retrieval for open-domain question answering," in Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP), 2020, pp. 6769-6781. | `33_Karpukhin_Dense passage retrieval for open-domain question answering.pdf` |
| [34] | N. Thakur, N. Reimers, A. Rücklé, A. Srivastava, and I. Gurevych, "BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models," in Proc. NeurIPS Datasets Benchmarks Track, 2021. | `34_Thakur_BEIR - A heterogeneous benchmark for zero-shot evaluation of information retrieval models.pdf` |
| [35] | P. He, J. Gao, and W. Chen, "DeBERTaV3: Improving DeBERTa using ELECTRA-style pre-training with gradient-disentangled embedding sharing," in Proc. Int. Conf. Learn. Represent. (ICLR), 2023. | `35_He_DeBERTaV3 - Improving DeBERTa using ELECTRA-style pre-training.pdf` |
| [36] | L. Zheng et al., "Judging LLM-as-a-judge with MT-Bench and Chatbot Arena," in Proc. Adv. Neural Inf. Process. Syst. (NeurIPS) Datasets Benchmarks Track, vol. 36, 2023, pp. 46595-46623. | `36_Zheng_Judging LLM-as-a-judge with MT-Bench and Chatbot Arena.pdf` |

## Strong support: truth discovery and belief revision (added after audit)

| No. | Reference | PDF |
| --- | --- | --- |
| [37] | X. Yin, J. Han, and P. S. Yu, "Truth discovery with multiple conflicting information providers on the web," in Proc. 13th ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining (KDD), 2007, pp. 1048-1052, doi: 10.1145/1281192.1281309. | `37_Yin_Truth discovery with multiple conflicting information providers on the web.pdf` (author copy, hanj.cs.illinois.edu) |
| [38] | X. L. Dong, L. Berti-Equille, and D. Srivastava, "Integrating conflicting data: The role of source dependence," Proc. VLDB Endow., vol. 2, no. 1, pp. 550-561, 2009, doi: 10.14778/1687627.1687690. | `38_Dong_Integrating conflicting data - The role of source dependence.pdf` (author copy, lunadong.com) |
| [39] | Y. Li, J. Gao, C. Meng, Q. Li, L. Su, B. Zhao, W. Fan, and J. Han, "A survey on truth discovery," ACM SIGKDD Explor. Newsl., vol. 17, no. 2, pp. 1-16, 2016, doi: 10.1145/2897350.2897352. | `39_Li_A survey on truth discovery.pdf` (arXiv:1505.02463v2 preprint) |
| [40] | C. E. Alchourrón, P. Gärdenfors, and D. Makinson, "On the logic of theory change: Partial meet contraction and revision functions," J. Symbolic Logic, vol. 50, no. 2, pp. 510-530, 1985, doi: 10.2307/2274239. | Paywalled; no PDF in `References/` (obtain via institutional access) |
| [41] | S. O. Hansson, "A survey of non-prioritized belief revision," Erkenntnis, vol. 50, no. 2-3, pp. 413-427, 1999, doi: 10.1023/A:1005534223776. | Paywalled; no PDF in `References/` (obtain via institutional access) |

## Methodology: human-written evaluation data (added after audit)

| No. | Reference | PDF |
| --- | --- | --- |
| [42] | J. Xu, A. Szlam, and J. Weston, "Beyond goldfish memory: Long-term open-domain conversation," in Proc. 60th Annu. Meeting Assoc. Comput. Linguistics (ACL), 2022, pp. 5180-5197, doi: 10.18653/v1/2022.acl-long.356. | `42_Xu_Beyond goldfish memory - Long-term open-domain conversation (MSC).pdf` |

## Counts

| Group | References | Count |
| --- | --- | --- |
| Core: benchmarks for memory hallucination, conflicts and forgetting | [1]-[8] | 8 |
| Core: memory revision and temporal validity | [9]-[15] | 7 |
| Strong support: contradiction detection and knowledge conflicts | [16]-[18] | 3 |
| Strong support: hallucination taxonomy and evaluation | [19]-[23] | 5 |
| Background: memory architectures and long-context use | [24]-[30] | 7 |
| Methodology: models, retrieval, calibration and evaluation | [31]-[36] | 6 |
| Strong support: truth discovery and belief revision | [37]-[41] | 5 |
| Methodology: human-written evaluation data | [42] | 1 |
| **Total** | | **42** |
