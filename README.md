# Mini-Frontier-Lab — Independent Technical Audit

A read-only, evidence-cited audit of
[`facebookresearch/Mini-Frontier-Lab`](https://github.com/facebookresearch/Mini-Frontier-Lab).

| | |
|---|---|
| **Upstream** | `https://github.com/facebookresearch/Mini-Frontier-Lab` |
| **Audited revision** | `main` @ `25de3af9be9063bb77c331ea509b99431908ed85` |
| **Upstream version** | `0.2.0` (`pyproject.toml`) |
| **Upstream license** | MIT |
| **Audit license** | MIT (see [`LICENSE`](LICENSE)) |
| **Mode** | Read-only, CPU-only. No upstream file was modified, committed, or pushed. |
| **Status** | Audit complete for the measurement machinery; GPU execution not attempted. |

> **Not affiliated with Meta or the Mini-Frontier-Lab authors.** This is an independent
> third-party review. All opinions are the auditor's and are labelled as such.

---

## What is Mini-Frontier-Lab?

Mini-Frontier-Lab is a benchmark of **LLM training work for agents**. It asks whether an agent can
carry out real AI-research engineering — pretraining, mid-training, SFT, RL, alignment, and serving —
against reproduced "Frontier" reference recipes on a single 8-GPU node.

It has two parts:

1. **29 single tasks**, each a Harbor task on one 8-GPU node, scored against a reproduced Frontier
   level ± SD.
2. **One five-stage full loop** that takes a model from random weights to a finished assistant:
   pretrain → midtrain → SFT → RL → preference tuning, then a single final evaluation.

The upstream citation frames the question as *"Can Agents Automate AI Research and Train Language
Models from Scratch?"*

---

## What this audit covers

| Area | Question |
|---|---|
| Architecture | How does a run actually flow from CLI to sandbox to grader? |
| Task design | What are all 29 tasks, and is the set balanced? |
| Methodology | Are the baselines, bars, and scores scientifically sound? |
| Verification | Can the grader be trusted, gamed, or contaminated? |
| RSI relevance | Does this measure recursive self-improvement, or something narrower? |
| Reproducibility | What can be rerun, and on what hardware? |
| Complementarity | How does it relate to CPU-only research harnesses such as AlgoLab? |

Every factual claim is tagged:

- **[F] fact** — directly traceable to a file, function, test, or line range in the upstream repo.
- **[I] interpretation** — reasoned inference, not stated by the authors.
- **[Q] unresolved** — requires execution or information the audit did not have.

---

## Headline findings

1. **`mfl` is a thin wrapper over Harbor.** It adapts a task to a provider, builds a `harbor run`
   command, and scores the result. It does not edit task folders. **[F]**
2. **Every one of the 29 tasks is an 8-GPU job.** Nothing in the benchmark set is CPU-only; only the
   bundled `smoke-hello` / `smoke-chain` demos are. **[F]**
3. **The bar is explicit and enforced in two places.** Rate bar = `frontier_level − sd`
   (or `+ sd` when lower is better); the grader must hold exactly that number, and a test checks it.
   **[F]**
4. **Grading is a separate sandbox.** Tasks declare `verifier.environment_mode = "separate"` and a
   structural test enforces it. **[F]** *(Actual isolation depends on the pinned Harbor version,
   which this audit did not execute — **[Q]**.)*
5. **Only the final stage of the full loop is graded.** Early-stage gains propagate only if they
   survive four later training stages. There is no per-stage credit assignment. **[F]**
6. **The benchmark measures execution, not self-improvement.** No code path lets an agent rewrite
   the grader, the task set, or the scoring loop. Benchmark success must not be equated with
   recursive self-improvement. **[I]**
7. **Contamination control is mixed.** Separate graders and held-out splits are structural; bans on
   eval-benchmark data are procedural and self-reported via `DATA_MANIFEST.json`. No automatic
   overlap detector was found. **[F]/[I]**
8. **Reproducibility is good for scoring logic, medium for numbers.** Deterministic score code and
   pinned data, but hardware-sensitive speed tasks and judge-based tasks are not bit-reproducible.
   **[F]/[I]**

---

## Repository layout

```
.
├── README.md                          # this file
├── LICENSE                            # MIT
├── EXECUTIVE_SUMMARY.md               # verdict, scorecard, top-5 CPU experiments
├── ARCHITECTURE.md                    # layout, execution path, named functions, diagrams
├── TASK_CATALOG.md                    # all 29 tasks + five-stage loop
├── METHODOLOGY_AUDIT.md               # design, baselines, scoring, stochasticity, licensing
├── VERIFICATION_AUDIT.md              # grader isolation, exploitability, provenance
├── RSI_CAPABILITY_ASSESSMENT.md       # RSI relevance across capabilities A–D
├── ALGOLAB_INTEGRATION_PROPOSAL.md    # complementarity + minimal testable experiment
├── REPRODUCTION_PLAN.md               # CPU-only plan, dependencies, first experiment
├── REFERENCES.md                      # every source, with paths and URLs
└── experiments/
    └── 001-frontier-verification/     # executed experiment (protocol, scorer, results, report)
```

---

## Experiment 001 — independent Frontier verification

**Verdict: ACCEPTED.** The first executed experiment, kept in
[`experiments/001-frontier-verification/`](experiments/001-frontier-verification/), independently
re-implements the published scoring equations (standard library only, no import of upstream scoring
in the independent path) and compares them against the upstream implementation and the upstream
grader constants.

| Check | Result |
|---|---|
| H1 — embedded grader thresholds equal declared `frontier_level ∓ sd − offset` | 40 / 40 pass |
| H2 — independent vs upstream arithmetic within `1e-9` | 1,240 comparisons, 0 disagreements, max diff `9.99e-16` |
| H3 — documentation and task configuration consistency | 109 / 109 pass |
| Synthetic trials (baseline, bar, level, above, below, gates, missing, invalid) | 400, scored by both implementations |

No discrepancies were found. The experiment validates the **measurement machinery only**; it is not
evidence about agent research capability or recursive self-improvement.

---

## Method and evidence standard

- **Read-only inspection** of the upstream working tree at the pinned revision.
- **Primary sources first:** task `README.md`, `task.toml`, `research/bars.toml`,
  `tests/`, `src/minifrontierlab/*.py`, and `docs/`.
- **No execution of GPU workloads**, no large checkpoint downloads, no paid APIs, no Daytona/Modal
  launches. Dependency installation was documented, not performed, in the audited session.
- Claims that could not be checked without execution are marked **[Q]** rather than asserted.

See [`REPRODUCTION_PLAN.md`](REPRODUCTION_PLAN.md) for the CPU-only experiments that *can* be run
without GPUs.

---

## Key upstream sources

| Topic | Source |
|---|---|
| Benchmark premise, table, citation | `README.md` |
| Authoritative task list | `tasks/catalog.toml` |
| Per-task levels and SDs | `tasks/README.md`, `tasks/*/research/bars.toml` |
| Run and scoring rules | `docs/running.md` |
| Full loop | `chains/full-loop/chain.toml`, `chains/full-loop/tasks/*/instruction.md` |
| Scoring code | `src/minifrontierlab/scoring.py` |
| Chain orchestration | `src/minifrontierlab/chain.py` |
| Structural invariants | `tests/test_tasks.py` |
| Independent regrade | `src/minifrontierlab/regrade.py`, `tests/test_regrade.py` |
| Reference replays | `docs/replays.md` |

---

## Limitations

- **No execution.** In the audited session the shell tool was permission-denied and paths outside
  the workspace were unreadable, so no upstream test was run and no sandbox was launched.
- **AlgoLab** was inspected through its public GitHub README and `REPRODUCIBILITY.md`, not a local
  clone.
- **GPU behavior, image builds, and judge drift** were not measured.
- **No performance claims** are made about any agent against any Frontier level; only the
  measurement machinery was audited.

---

## License

This audit is released under the MIT License. See [`LICENSE`](LICENSE). The upstream project is
separately MIT-licensed by its authors; this repository contains no upstream source code.
