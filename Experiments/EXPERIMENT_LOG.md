# Experiment log

One entry per run, newest at the top. Never edit a past entry; add a correction entry instead.
Results from test users or test subsets are allowed only after the configuration is frozen (see the freeze record).

## Fixed settings (update only with a dated note)

| Item | Value |
| --- | --- |
| Dataset manifest | `Datasets/DATASET_MANIFEST.md` (all 11 files verified against official releases, 2026-11-10) |
| HaluMem development users (12) | _list the 12 user UUIDs here once the split seed is drawn_ |
| HaluMem test users (8, locked) | _list the 8 user UUIDs here_ |
| Fold assignment (4 folds x 3 users) | _user UUID -> fold_ |
| MemConflict development users (6) | _list user ids once the split seed is drawn (added 2026-11-12)_ |
| MemConflict test users (24, locked) | _list user ids_ |
| Model-scale check model | Qwen3-8B, 4-bit, via Ollama: optional, not installed |
| Split / sampling seed | _e.g. 20261110_ |
| LongMemEval subset | _question IDs file + seed_ |
| PersonaMem 128K sample | _question IDs file + seed_ |
| Hardware | Lenovo Legion 5: RTX 5060 Laptop 8 GB VRAM, Intel Core i7 13th gen HX, 16 GB DDR5 (planned 2026-11-12; GPU power limit to record) |
| Primary LLM (extraction, adjudication, answering) | `qwen3:4b-instruct-2507-q4_K_M`, digest 0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0, non-thinking (pulled 2026-11-12) |
| Judge LLM (different family) | `gemma3:4b-it-qat`, digest b0313423c9448adfab711aacbc9d0b885a390eb31f1145d7f8495d1e6f84f257 (pulled 2026-11-12) |
| Second judge (agreement only) | Phi-4-mini, 4-bit, via Ollama: optional, not installed |
| Inference server | Ollama 0.40.16 at http://127.0.0.1:11434; OLLAMA_FLASH_ATTENTION=1, OLLAMA_KV_CACHE_TYPE=f16, OLLAMA_NUM_PARALLEL=2 (user environment variables); context 4,096 |
| Embedding model | BAAI bge-small-en-v1.5 (changed 2026-11-12; revision to record) |
| NLI model | DeBERTa-v3-base MNLI checkpoint (name + revision to record) |
| Retrieved-context token budget | 2,048 tokens (planned) |
| Work folder (outside OneDrive) | `C:\fdm_work\` (cache, Parquet, stores, results) |
| Execution budget | About 24 GPU-hours; executed subsets in `08_Research_Methodology.md` Table 10.1 |
| Temperature | 0 |

## Freeze record

| Date | What was frozen | Commit / file hash | By |
| --- | --- | --- | --- |
| | Models, calibration maps, thresholds, prompts, code | | |

## Runs

### R-20261113-01: full run of the 10-hour execution (Sections 1-12)

- **Code:** `FDM_Memory_Reliability.ipynb` (full mode); results in `C:\fdm_work\results\phase_*`; summary and tables in `Experiments/RESULTS.md`.
- **Splits (seed 20261110):** HaluMem 12 dev / 8 test users (6 dev users ingested: folds 0-1); MemConflict 6 dev / 24 test users; LongMemEval 10% dev.
- **Questions:** main 1,000; ablation 300; small 60 (Methodology Section 11, executed scope).
- **Tuned on development data only:** tau_h = 0.9, tau_l = 0.2, evidence gate 0.40 (at the lower edge of its grid: effectively off), alignment threshold 0.59 (judge agreement 0.75).
- **LLM work:** 4,823 extraction calls (144.5 min), 8,062 adjudication calls, about 5,600 answer calls, about 2,100 judge calls; 7,776 answers scored.
- **Problems found and fixed during the run:** (1) model reloads when calls used different context sizes: one context size (8,192) for all calls; (2) the conflict stage first sent 61% of pairs to the LLM: candidates reduced to the most similar record and the LLM limited to single-valued-slot or NLI-contradictory pairs (26% sent); (3) the embedder and NLI model on the GPU pushed VRAM to 7.7 GB and Windows paged GPU memory, slowing answers from 0.8 to 7.9 s: helper models moved to the CPU during answering (FDM_AUX_DEVICE=cpu).
- **Results:** see `Experiments/RESULTS.md`. H2 supported; H1 not supported at answer level (memory-level false updates reduced by about a third); H3 and H4 not supported.
- **Freeze note:** thresholds and prompts were fixed before test questions were answered; test users were not used for tuning. A formal freeze-record commit was not made before the run because of the time limit.


### R-20261112-01: Section 0, environment and model benchmark

- **Purpose:** check the environment and models, and measure real speed to recompute the 24-hour budget.
- **Code:** `FDM_Memory_Reliability.ipynb`, Section 0 (cells 0.1-0.7). Outputs in `C:\fdm_work\results\phase_00_environment\`.
- **Hardware:** RTX 5060 Laptop 8 GB (driver 592.15), Python 3.12.0, Ollama 0.40.16.
- **Results:** Qwen3-4B: 97 tokens/s generation, 3,900 tokens/s prompt, 10/10 valid JSON, about 4.7 GB VRAM incl. desktop. Gemma-3-4B-qat: 82 and 4,200 tokens/s, 10/10 valid JSON, about 5.7 GB. Effective seconds per call with 2 parallel requests: extraction 2.43, answer 1.09, judge 0.54. Recomputed budget: **18.9 GPU-hours** (cap 24).
- **Problems found and fixed:** (1) `localhost` added about 2 s per call (IPv6 fallback); switched to 127.0.0.1, first budget estimate fell from 40.7 to 19.3 GPU-hours. (2) Uncached repeats were identical for only 4 of 10 prompts with the 8-bit KV cache; 7-9 of 10 with the 16-bit cache, which is now used. Exact reproducibility is provided by the call cache.
- **Decision / next step:** gate passed. Next: git repository, then Section 1 (data adapters for the seven benchmarks).

### C-20261112-01: correction to R-20261110-01 (code location)

- **What is corrected:** R-20261110-01 states that `src/memrel/schema.py`, `src/memrel/temporal.py`, `src/memrel/adapters/`, `tests/test_adapters.py` (17 tests) and `scripts/adapter_report.py` exist. As of 2026-11-12 none of these files are in the project folder; only their output, `Experiments/adapter_report.md`, remains.
- **Status:** the counts and anomalies reported in R-20261110-01 and `adapter_report.md` stand as recorded results of that prototype, but cannot be re-run from this folder. The adapters will be rebuilt in Phase 1 (`Research Documents/08_Research_Methodology.md`, Section 16) under git, and the reproduced counts compared with R-20261110-01.
- **Also decided (2026-11-12):** all models run locally (fixed settings above); H2 split into H2a/H2b; hallucination rate marked "Anchored"; baseline B7 (REAL-style) added. See `Research Documents/10_Audit_and_Roadmap.md`.

### R-20261110-01: dataset adapters and temporal representation (no LLM calls)

- **Purpose:** build and verify adapters for HaluMem, MemConflict and Memora with a common temporal schema, before any reliability model.
- **Code:** `src/memrel/schema.py`, `src/memrel/temporal.py`, `src/memrel/adapters/`; tests `tests/test_adapters.py` (17 tests, all passing); report `scripts/adapter_report.py` -> `Experiments/adapter_report.md`. No git repository yet: initialise one before the first model run so commits can be logged.
- **Data:** files as listed in `Datasets/DATASET_MANIFEST.md` (all hashes verified).
- **Verified schema facts:**
  - HaluMem: session start/end and turn timestamps to the second; questions have no time field and are asked after their session (asked_at = session end); 2,825 of 3,467 questions (81.5%) state a reference date in the text, in mixed formats.
  - MemConflict: session dates to the day; no turn timestamps; no dates in questions; question ids restart per session (made unique as user:session:id); convention: query asked immediately after the conflict-bearing session (MemConflict only).
  - Memora: session and question dates to the day; several sessions per date (order by session_id); relative phrases ("this week", "the last 3 months") resolved against question_date.
- **Counts reproduced:** HaluMem 20 users, 1,387 sessions, 3,467 questions, 14,948 gold memory points, 3,122 updates (all with original memory); MemConflict 30 users, 1,579 sessions, 3,750 questions (2,946 dynamic, 360 static, 444 conditional); Memora 10 personas, sessions 1,551 / 6,150 / 19,913 and questions 150 / 150 / 300 (weekly / monthly / quarterly).
- **Data anomalies handled (all recorded in session metadata):**
  - HaluMem: 5 of 1,367 session transitions start earlier on the same day than the previous session; kept in released feed order and flagged.
  - MemConflict: 24 malformed assistant messages repaired (three wrapper formats); 12 empty assistant messages dropped (10 blank, 2 without content).
- **Temporal scope (rule-based, after audit-driven fixes):** HaluMem 44.4% historical / 37.6% current / 18.0% unspecified; MemConflict 79.2% / 19.9% / 0.9% (most questions ask how a state changed); Memora 100% current in all three periods.
- **Rule audit:** first-pass samples showed systematic errors (quoted titles triggering cues, missed past-dated events, hypothetical questions, contractions, change questions, rolling windows); rules fixed and the cases added as regression tests. A proper hand-labelled accuracy estimate is still to do: label 100 questions per benchmark from `adapter_report.md`-style samples and record agreement here.
- **No times invented:** asserted by tests (query_time is None unless provided by the data, stated in the question, resolved from a relative phrase against a known asked_at, or equal to asked_at for current-state questions).
- **Decision / next step:** adapters frozen for development use. Next: gold-memory alignment module (four outcomes with stored evidence and decisions), then the newest-wins baseline.

### Run template (copy for each run)

- **Run ID:** R-YYYYMMDD-NN
- **Date / time:**
- **Purpose / hypothesis:** (e.g. H1, ablation E3)
- **System / configuration:** (baseline B1-B6 or E1-E6; config file path + hash)
- **Code version:** (git commit)
- **Dataset and split:** (benchmark, subset file, dev fold k or locked test)
- **Models:** (answer LLM, judge LLM, embedding, NLI; exact IDs)
- **Prompts:** (file paths + hashes)
- **Thresholds / hyperparameters:** (tau_h, tau_l, lambda, beta, K, regularization, decay constants)
- **Metrics computed:** (names, as defined in paper Table IX)
- **Results:** (values with 95% CIs; per-fold mean +/- sd for development runs)
- **Cost:** (LLM calls, input/output tokens, wall time, approximate cost)
- **Cache location:** (path to cached LLM outputs)
- **Observations / errors:**
- **Decision / next step:**
