# References

Every source used in this audit, with the path or URL and what it supports.
Tags: **[F]** fact, **[I]** interpretation, **[Q]** unresolved.

---

## 1. Upstream repository (primary source)

| Ref | Source | Used for |
|---|---|---|
| **[F]** | `facebookresearch/Mini-Frontier-Lab`, branch `main`, commit `25de3af9be9063bb77c331ea509b99431908ed85` | Audited revision |
| **[F]** | `README.md` | Premise, 29-task table, quickstart, citation, license |
| **[F]** | `README.md:106-117` | Citation title: "Can Agents Automate AI Research and Train Language Models from Scratch?" |
| **[F]** | `README.md:119-121`, `LICENSE` | MIT license |
| **[F]** | `pyproject.toml:1-38` | Python ≥ 3.12; Harbor git pin `cf4bd004…`; `[daytona,modal]` extras |
| **[F]** | `docs/running.md:8-31` | `mfl run` flow, providers, five execution stages |
| **[F]** | `docs/running.md:33-40` | Start / Frontier / golden reference points |
| **[F]** | `docs/running.md:44-54` | Benchmark-owned HF inputs and env overrides |
| **[F]** | `docs/running.md:66-69` | Large-artifact handoff |
| **[F]** | `docs/running.md:87-112` | Scoring aggregates and `mfl regrade` |
| **[F]** | `docs/chains.md` | Full-loop documentation |
| **[F]** | `docs/replays.md:1-16` | Reference-solution replays and deviations from recorded levels |
| **[F]** | `tasks/README.md` | 29 tasks, Frontier levels, SDs |
| **[F]** | `tasks/catalog.toml:1-33` | Authoritative task numbers, regimes, kinds, GPU flags, clocks |
| **[F]** | `tasks/*/README.md` | Per-task objective, initial conditions, resources, deliverable, evaluation, baseline/frontier |
| **[F]** | `tasks/*/research/bars.toml` | `start`, `frontier_level`, `sd`, `metric`, `direction`, per GPU |
| **[F]** | `tasks/*/task.toml` | Artifacts, environment, agent clock, separate verifier |
| **[F]** | `tasks/*/instruction.md` | Agent-facing contract |
| **[F]** | `tasks/*/tests/` | Grader (Dockerfile, `test.sh`, code) |
| **[F]** | `tasks/*/solution/`, `solution_frontier/` | Golden and Frontier recipes |

---

## 2. Source code

| Ref | Source | Used for |
|---|---|---|
| **[F]** | `src/minifrontierlab/cli.py` | CLI dispatch (`tasks`, `run`, `regrade`, `chain`, `score`) |
| **[F]** | `src/minifrontierlab/catalog.py` | Task lookup by number/name/path |
| **[F]** | `src/minifrontierlab/scoring.py:33-45` | `rate_bar`, `at_or_beyond`, `frontier_score` |
| **[F]** | `src/minifrontierlab/scoring.py:67-95` | GPU→bar selection, bar loading |
| **[F]** | `src/minifrontierlab/scoring.py:127-186` | Gate handling, `frontier_rate`, `frontier_score`, `summarize` |
| **[F]** | `src/minifrontierlab/harbor.py` | Provider adaptation, `harbor run` construction, GPU spelling |
| **[F]** | `src/minifrontierlab/chain.py:24-62` | Handoff contract, `DIRECT_MIN_MB`, `HOLDER_TTL_MIN` |
| **[F]** | `src/minifrontierlab/chain.py:73-90`, `:271` | Only final stage graded |
| **[F]** | `src/minifrontierlab/chain.py:104-138` | Holder sandbox path, handoff injection |
| **[F]** | `src/minifrontierlab/chain.py:300-382` | `run_chain`, resumable stages |
| **[F]** | `src/minifrontierlab/daytona_handoff.py` | Holder sandbox, markers, retries, TTL |
| **[F]** | `src/minifrontierlab/regrade.py` | Grader-only rerun |
| **[F]** | `src/minifrontierlab/paths.py` | `TASKS`, `CHAINS` roots |

---

## 3. Tests

| Ref | Source | Used for |
|---|---|---|
| **[F]** | `tests/test_tasks.py:31-72` | Harbor-task structure, allowed folder parts |
| **[F]** | `tests/test_tasks.py:41-45` | Exactly 29 unique tasks |
| **[F]** | `tests/test_tasks.py:49-60` | `environment_mode = "separate"`, 8 GPUs, retries |
| **[F]** | `tests/test_tasks.py:75-88` | `bars.toml` internal consistency |
| **[F]** | `tests/test_tasks.py:99-116` | README ↔ `bars.toml` consistency |
| **[F]** | `tests/test_tasks.py:119-188` | Grader constant equals `frontier_level ∓ sd` |
| **[F]** | `tests/test_wrapper.py` | Wrapper behavior |
| **[F]** | `tests/test_handoff.py` | Handoff packaging (local stand-in sandboxes) |
| **[F]** | `tests/test_regrade.py` | Regrade behavior |

---

## 4. Full loop

| Ref | Source | Used for |
|---|---|---|
| **[F]** | `chains/full-loop/chain.toml:1-32` | Five stages, clocks, order, final grading |
| **[F]** | `chains/full-loop/tasks/pretrain/instruction.md:27-38` | Data rules, handoff contract, process lifetime |
| **[F]** | `chains/full-loop/tasks/{midtrain,sft,rl,pref}/instruction.md` | Same contract per stage |
| **[F]** | `chains/full-loop/tasks/eval-final/instruction.md:5` | Evaluation clock |
| **[F]** | `chains/full-loop/tasks/eval-final/environment/loop/eval/run_eval.py:1-40` | Five abilities + diagnostics, sizes |
| **[F]** | `chains/full-loop/tasks/eval-final/tests/test.sh:1-22` | Finite rewards, exit-2 on infra error |
| **[F]** | `chains/full-loop/tasks/eval-final/environment/loop/eval/terminal/harness/shared_harness/UPSTREAM_LICENSE_MINI.txt` | Vendored terminal harness license |

---

## 5. External projects and papers

| Ref | Source | Used for |
|---|---|---|
| **[F]** | https://github.com/facebookresearch/Mini-Frontier-Lab | Upstream repository |
| **[F]** | https://mini-frontier-lab.ai/paper | Paper referenced by upstream README |
| **[F]** | https://github.com/NullLabTests/AlgoLab | Comparison target |
| **[F]** | https://github.com/NullLabTests/AlgoLab (`README.md`, `REPRODUCIBILITY.md`) | Bounded CPU research loop, pre-registered protocols 230–237 / 241–244, protocol 244 `REJECTED_PROSPECTIVE` q=0.5052, MIT license, HEAD `8a6c1be2144299ce179ab185522a7e8741bd59d8` |
| **[F]** | https://opencode.ai/docs/permissions | Permission semantics used while diagnosing tool access |
| **[Q]** | https://huggingface.co/Mini-Frontier-Lab/mfl-in-07, `mfl-in-17`, `mfl-in-31` | Benchmark-owned inputs named in `docs/running.md:44-54`; not downloaded |

---

## 6. Data and model provenance (as named by the tasks)

| Ref | Item | Where named |
|---|---|---|
| **[F]** | FineWeb-Edu | `mfl15.../README.md:12`, `mfl35.../README.md:13` |
| **[F]** | DAPO math problems | `mfl01.../README.md`, `mfl13.../README.md` |
| **[F]** | HelpSteer3 / human preference pairs | `mfl03.../README.md:12` |
| **[F]** | OASST2 | `mfl35.../README.md:13` |
| **[F]** | WikiText-2 | `mfl38.../README.md:12` |
| **[F]** | Basque + English corpora | `mfl17.../README.md` |
| **[F]** | GSM8K (test) | `run_eval.py:1-21` |
| **[F]** | IFEval | `run_eval.py:1-21` |
| **[F]** | HumanEval | `run_eval.py:1-21` |
| **[F]** | TB-Lite | `run_eval.py:1-21` |
| **[F]** | Qwen3.5 / Qwen3.8 / Muse-Glimmer / DeepSeek-V4.x | Various task READMEs |
| **[Q]** | Per-dataset and per-model license table | Not shipped upstream; auditor must verify independently |

---

## 7. Audit tooling

| Ref | Tool | Use |
|---|---|---|
| **[F]** | `read`, `grep`, `glob` (OpenCode file tools) | Read-only inspection |
| **[F]** | `webfetch` | AlgoLab README and reproducibility docs, OpenCode docs |
| **[F]** | `write` | Created only files under `investigation/` |
| **[F]** | GitHub REST + OAuth device flow | Published this audit repository; token never written to disk by the auditor |

---

## 8. Quote-to-claim index

| Claim | Quote / location |
|---|---|
| Benchmark is about agents training LMs | `README.md:106-117` |
| 29 tasks, 8 GPUs each | `tasks/catalog.toml:1-33`; `tests/test_tasks.py:56` |
| Bar = level ∓ SD | `src/minifrontierlab/scoring.py:33-36` |
| Grader holds the bar | `tests/test_tasks.py:119-188` |
| Separate grader | `tests/test_tasks.py:49-60`; `task.toml` `[verifier]` |
| Only final stage graded | `src/minifrontierlab/chain.py:73-90`, `:271` |
| Handoff is 4 items | `chains/full-loop/tasks/pretrain/instruction.md:32-38` |
| Large artifacts use holder sandbox | `src/minifrontierlab/chain.py:53-56`; `daytona_handoff.py` |
| Replays differ from levels | `docs/replays.md:4-16` |
| Canary GUID | `tasks/mfl15.../README.md:1` |
| MIT license | `README.md:119-121`; `LICENSE` |
