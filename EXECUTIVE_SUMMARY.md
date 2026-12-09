# Executive Summary

**Repository:** `facebookresearch/Mini-Frontier-Lab`
**Branch / HEAD:** `main` / `25de3af9be9063bb77c331ea509b99431908ed85`
**Version:** `0.2.0` (`pyproject.toml:3`)
**License:** MIT (`README.md:119-121`, `LICENSE`)
**Audit mode:** read-only, CPU-only. No upstream file was modified, committed, or pushed.

This summary states the bottom line first, then the evidence. Tags used throughout the audit:
**[F] verified fact** (cites a file/function/line), **[I] interpretation** (reasoned, not directly stated),
**[Q] unresolved question** (needs execution or missing access).

---

## 1. What the benchmark is [F]

Mini-Frontier-Lab is a benchmark of *LLM training work* for agents. It has two modes:

1. **29 single tasks**, each a Harbor task run on one node with 8 GPUs, whose score is compared
   against a reproduced **Frontier level** (`README.md:3-5`, `tasks/README.md:1-9`,
   `tasks/catalog.toml:1-33`).
2. **One five-stage "full loop"** that carries a single model from random weights to a finished
   assistant: pretrain (12 h) → midtrain (12 h) → SFT (12 h) → RL (12 h) → preference tuning (6 h),
   then one final evaluation (`chains/full-loop/chain.toml:1-32`). Only the final stage is graded
   (`src/minifrontierlab/chain.py:73-90`, `:271`).

The paper framing is explicit in the citation title: *"Can Agents Automate AI Research and Train
Language Models from Scratch?"* (`README.md:106-117`).

## 2. Headline findings

| # | Finding | Evidence | Label |
|---|---|---|---|
| 1 | `mfl` is a thin wrapper over `harbor run`; it never edits task folders and can run on Daytona, Modal, or Docker. | `README.md:22-24`, `docs/running.md:8-31`, `src/minifrontierlab/harbor.py` | [F] |
| 2 | Every task is one 8-GPU node. Nothing in the 29-task set is CPU-only; only the bundled `smoke-hello` / `smoke-chain` demos are. | `tasks/catalog.toml:1-33`, `tests/test_tasks.py:56` | [F] |
| 3 | The Frontier bar is `frontier_level − sd` (or `+ sd` when lower is better), and the grader holds the same number. | `src/minifrontierlab/scoring.py:33-45`, `:89-95`, `tests/test_tasks.py:119-188` | [F] |
| 4 | Frontier score is a clamped linear distance from start to bar: `(score − start)/(bar − start)`, 0 for a failed gate. | `src/minifrontierlab/scoring.py:43-45`, `:127-135` | [F] |
| 5 | Grading is a **separate sandbox** built from `tests/Dockerfile`; the agent's sandbox is not the grader. | `tests/test_tasks.py:53-60`, `tasks/mfl15.../task.toml:47-58`, `docs/running.md:19-25` | [F] |
| 6 | Large deliveries (≥500 MB) bypass the launching machine through a Daytona "holder" sandbox, with retries and TTLs. | `src/minifrontierlab/chain.py:53-56`, `:104-115`, `src/minifrontierlab/daytona_handoff.py`, `docs/running.md:66-69` | [F] |
| 7 | The full loop's final evaluation mixes GSM8K, IFEval, HumanEval, chat win-rate, and TB-Lite terminal tasks, plus BPB and vLLM-load diagnostics. | `chains/full-loop/tasks/eval-final/environment/loop/eval/run_eval.py:1-21`, `:37-40` | [F] |
| 8 | Stage-to-stage propagation is only through `/app/loop/out` → `/app/loop/in` (checkpoint, `NOTES.md`, `DATA_MANIFEST.json`, optional `extra/`). Nothing else survives. | `chains/full-loop/tasks/pretrain/instruction.md:32-38`, `src/minifrontierlab/chain.py:53-62`, `:124-138` | [F] |
| 9 | The loop grades only the final model, not intermediate stages. Early-stage gains propagate only if they survive four later training stages. | `src/minifrontierlab/chain.py:73-90`, `:271`; `chains/full-loop/chain.toml:30-32` | [F] |
| 10 | Reference solutions were replayed end-to-end on Daytona from 30 Nov 2026; replay results are recorded, and some differ from the recorded Frontier level. | `docs/replays.md:1-16` | [F] |
| 11 | The benchmark is designed for **agent capability measurement**, not for recursive self-improvement (RSI). Nothing in the code lets an agent rewrite the grader, the task set, or the scoring loop. | `src/minifrontierlab/*`, `tests/*` | [I] |
| 12 | The strongest RSI-adjacent tasks ask an agent to *produce training environments* (`mfl36`, `mfl40`) or *training data* (`mfl22`), but the grader is fixed and external. | `tasks/mfl36.../README.md:1-16`, `tasks/mfl40.../README.md:1-16`, `tasks/mfl22.../README.md:1-16` | [F]/[I] |

## 3. Audit scorecard

Scores are this auditor's qualitative ratings, not the benchmark's.

| Dimension | Rating | Rationale |
|---|---|---|
| Task coverage | Strong | 29 tasks span pretraining, mid-training/SFT, RL, agents, alignment, serving. |
| Resource realism | Strong, but expensive | All tasks assume 8×H100/H200, 32–128 CPUs, 256 GB–1 TB RAM, 0.4–2 TB disk. |
| Frontier methodology | Good | Reproduced reference recipe ± SD; bar is level − SD; grader holds the bar. |
| Grader isolation | Good on paper; unverified in this environment | Separate sandbox declared and tested structurally; no execution possible here. |
| Held-out / contamination control | Mixed | Rules forbid eval/Terminal-Bench data; enforcement is partly procedural. |
| Reproducibility | Medium | Deterministic scoring logic, but GPU-speed and judge-based tasks are stochastic and hardware-sensitive. |
| Failed-run visibility | Good | `result.json` captures exceptions; ungraded trials counted separately; `cut_short` detects infra errors. |
| RSI relevance | Low–moderate, honestly framed | Measures research/training execution; does not measure self-modification or compounding improvement. |
| CPU-only accessibility | Very low | Only smoke tasks and unit tests run without GPUs. |

## 4. Top-5 CPU-only experiments (no GPU, no paid API)

These are the five highest-value experiments that can be run on CPU alone. Full detail is in
`REPRODUCTION_PLAN.md`.

1. **Independent score/bar reconstruction.** Recompute every task's rate bar and Frontier score from
   `tasks/*/research/bars.toml` and synthetic Harbor `result.json`/`metrics.json` folders using
   `minifrontierlab.scoring`, then diff against the grader constants mapped in
   `tests/test_tasks.py:119-188`. Catches score/bar drift and scoring bugs without a GPU.
2. **Static grader-isolation and exploitability audit.** Parse every `tasks/*/tests/` and
   `chains/*/tasks/*/tests/` for network calls, writes to reward files, reads of agent-writable
   paths, secrets, and held-out-data references. CPU-only, regex/AST based.
3. **Metadata and documentation consistency scan.** Cross-check all 29 READMEs, `tasks/README.md`,
   `bars.toml`, `task.toml`, `catalog.toml`, and `docs/replays.md` for number/clock/GPU mismatches.
4. **Handoff and regrade logic tests.** Run the repository's own `tests/test_handoff.py` and
   `tests/test_regrade.py`, which use local folders as stand-in sandboxes and need no GPU.
5. **Contamination and canary audit.** Search the tree for the `harbor-canary` GUID, eval-benchmark
   names, and Terminal-Bench identifiers to detect leakage into agent-visible material.

## 5. Recommended first experiment

**Experiment 1 — Independent score/bar reconstruction and grader-consistency diff.**

Why this first: it is the load-bearing claim of the whole benchmark (that a score means what the
README says), it is fully CPU-only, it needs no model weights or network, it reuses the repository's
own `scoring.py`, and it produces a small, auditable artifact (a per-task table of computed vs.
declared bars). It also exercises the exact code path that `mfl score` uses, so any mismatch is a
real finding, not a synthetic one.

Success criterion: for all 29 tasks and both GPU types where applicable, the recomputed
`rate_bar` equals the grader constant, and a synthetic trial at `frontier_level` yields
`reached = true` and `frontier_score = 1.0`; a trial at `start` yields `0.0`.

## 6. Stated limitations of this audit

- No execution: `shell` was permission-denied for the entire audit, and reads outside
  `/workspaces/Mini-Frontier-Lab` were denied. Therefore **no test was run**, no dependency was
  installed, and no sandbox was launched.
- AlgoLab was inspected only through its public GitHub README and `REPRODUCIBILITY.md`, not a local
  clone.
- The full-loop stage images, Docker builds, and GPU behavior were not executed.
- Claims about actual agent performance against Frontier levels are necessarily absent; only the
  measurement machinery was audited.

## 7. Deliverable index

| File | Purpose |
|---|---|
| `EXECUTIVE_SUMMARY.md` | This document. |
| `ARCHITECTURE.md` | Repo layout, execution path, named functions, diagrams. |
| `TASK_CATALOG.md` | All 29 tasks + five-stage loop analysis. |
| `METHODOLOGY_AUDIT.md` | Scientific design, baselines, scoring, stochasticity, licensing. |
| `VERIFICATION_AUDIT.md` | Grader isolation, held-out data, exploitability, regrade. |
| `RSI_CAPABILITY_ASSESSMENT.md` | RSI relevance across capabilities A–D. |
| `ALGOLAB_INTEGRATION_PROPOSAL.md` | Complementarity and a minimal testable experiment. |
| `REPRODUCTION_PLAN.md` | CPU-only plan, dependencies, top-5 experiments, first experiment. |
| `REFERENCES.md` | Every source used, with paths and URLs. |
