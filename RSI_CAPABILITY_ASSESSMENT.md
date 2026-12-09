# RSI Capability Assessment

**Subject:** How relevant is Mini-Frontier-Lab to recursive self-improvement (RSI)?
**Sources:** `README.md` (citation title), `tasks/*/README.md`, `tasks/catalog.toml`,
`chains/full-loop/chain.toml`, `chains/full-loop/tasks/*/instruction.md`,
`src/minifrontierlab/chain.py`, `src/minifrontierlab/scoring.py`, `tests/test_tasks.py`.

Tags: **[F]** fact, **[I]** interpretation, **[Q]** unresolved.

---

## 0. A necessary warning

Benchmark success is **not** recursive self-improvement. RSI requires a system that improves the
*mechanism that produces improvements*, with the gains compounding across iterations. A benchmark can
measure useful sub-capabilities without demonstrating any closed loop. This document therefore
separates **what the benchmark measures** from **what RSI would require**, and never equates them.

**[F]** Nothing in the audited code lets an agent modify the grader, the task set, the Frontier bars,
or the scoring loop. The agent runs inside a container against a fixed task; the grader runs in a
separate sandbox; the bars are replicated in the grader and checked by a test
(`docs/running.md:19-27`, `tests/test_tasks.py:49-60`, `:119-188`). There is no RSI loop in the
machinery.

---

## 1. Capability framework A–D

This is the auditor's framing, chosen to separate execution from self-improvement.

| ID | Capability | What it would mean |
|---|---|---|
| **A** | **Research engineering** | Execute a specified ML objective end-to-end under a budget: train, tune, debug systems, hit a metric. |
| **B** | **Scientific judgment** | Form a hypothesis, design an experiment, forecast outcomes, and transfer findings across scale. |
| **C** | **Environment & data construction** | Build the tasks, data, and curricula that train or evaluate other models. |
| **D** | **Self-modification / closed-loop improvement** | Improve the agent's own scaffolding or training pipeline, and compound gains across iterations. |

---

## 2. Assessment by capability

### A. Research engineering — **strongly measured**

**[F]** 20 of 29 tasks are `kind = model` (`tasks/catalog.toml`), spanning pretraining, mid-training,
SFT, RL, alignment, and inference. Each has a concrete metric, a start score, a reproduced Frontier
level, and a clock.

Examples:

- `mfl15` — pretrain from random weights, 12 h (`mfl15.../README.md`).
- `mfl02` — 27B model on 1M-token sequences, systems throughput (`mfl02.../README.md`).
- `mfl13`/`mfl14` — RL with quantized and stale rollouts (`mfl13.../README.md`, `mfl14.../README.md`).
- `mfl42` — serve a 763B model faster without quality loss (`mfl42.../README.md`).

**[I]** This is the benchmark's center of gravity and its most credible contribution: it measures
whether an agent can do real, expensive ML engineering, not toy puzzles. It is a prerequisite for
RSI but not evidence of it.

**Rating: Strong.**

### B. Scientific judgment — **partially measured**

**[F]** A minority of tasks reward judgment rather than raw execution:

- `mfl16` — forecast the loss of a 50×-compute run; scored on percent error (`mfl16.../README.md`).
- `mfl33` — find changes that survive 40× compute and predict the gain (`mfl33.../README.md`).
- `mfl20` — smallest model to a target loss, with a pre-registered prediction (`mfl20.../README.md`).
- `mfl17` — forecast the value of more data for a low-resource language (`mfl17.../README.md`).

**[I]** These are genuine forecasting/transfer tests. But the hypothesis space is narrow: the
objective and metric are given, and the agent is not asked to choose *what* to investigate. That is
scientific *execution* under a supplied question, not autonomous science.

**Rating: Moderate (narrow but real).**

### C. Environment & data construction — **measured, but bounded**

**[F]** Three tasks directly ask the agent to build training material:

- `mfl36` — write ≤350 original terminal-agent tasks that a 27B model fails (`mfl36.../README.md`).
- `mfl40` — same idea at larger scale with two models and a harder failure test
  (`mfl40.../README.md`).
- `mfl22` — build fine-tuning data that improves a terminal agent under a fixed recipe
  (`mfl22.../README.md`).

Plus `mfl17` and `mfl30` measure data curation effects.

**[I]** This is the most RSI-adjacent area: an agent that can reliably *manufacture* training
environments is one ingredient of a self-improving loop. But the outer loop is still fixed — the
grader, the acceptance checks, and the student model are supplied by the benchmark. The agent
generates content, not the improvement mechanism.

**Rating: Moderate.**

### D. Self-modification / closed-loop improvement — **not measured**

**[F]** Evidence against a self-modification measurement:

- The agent cannot modify the task, grader, bars, or scoring code; they are outside its sandbox or
  replicated in the grader (`tests/test_tasks.py:49-60`, `:119-188`).
- The full loop grades **only the final model** (`chain.py:73-90`, `:271`); intermediate rewards are
  not part of the score.
- Handoff between stages is limited to `checkpoint/`, `NOTES.md`, `DATA_MANIFEST.json`, and optional
  `extra/` (`pretrain/instruction.md:32-38`). `extra/` can carry code, so an agent *could* pass its own
  tooling forward — but that is reuse, not self-modification, and it is never scored as such.
- There is no mechanism by which a later iteration changes the evaluation the next iteration faces.

**[I]** The closest thing to a closed loop is the five-stage chain, and it is an **integration test**,
not a compounding experiment: no per-stage credit assignment, one final score, no iteration over the
agent's own process. Passing it demonstrates endurance and handoff discipline, not RSI.

**Rating: Absent.**

---

## 3. Summary matrix

| Capability | Measured? | Strength | Representative tasks | RSI relevance |
|---|---|---|---|---|
| A. Research engineering | Yes | Strong | 15, 2, 13, 14, 34, 42 | Prerequisite |
| B. Scientific judgment | Partly | Moderate | 16, 33, 20, 17 | Prerequisite |
| C. Env/data construction | Yes | Moderate | 36, 40, 22, 30 | Ingredient |
| D. Self-modification / closed loop | No | — | (chain is integration only) | Defining feature of RSI |

---

## 4. What would be needed to measure RSI

**[I]** Not present in this benchmark, and out of scope for it:

1. **A modifiable improvement mechanism.** The agent can edit the pipeline that trains/evaluates the
   next model, and the edit is scored.
2. **Iteration with carry-over.** Multiple rounds where round *n+1* starts from round *n*'s improved
   process, not just its weights.
3. **Compounding metric.** Gains that grow super-linearly with rounds, measured against a
   non-adaptive baseline.
4. **Held-out meta-evaluation.** The evaluation itself must not be gameable by the agent's edits.

Mini-Frontier-Lab deliberately fixes (1) and (4) to make measurement clean. That is the right choice
for a benchmark of *execution*, and the wrong shape for measuring RSI.

---

## 5. Honest verdict

**[I]** Mini-Frontier-Lab is a serious, well-instrumented benchmark of **capability A**, with credible
probes of **B** and **C**. It provides **no evidence about D**. Its framing is honest — the citation
asks whether agents can "automate AI research and train language models from scratch", which is a
claim about execution, not about self-improvement.

Any statement of the form *"this benchmark shows progress toward RSI"* would be unsupported by the
artifacts audited here. The correct claim is narrower: *"this benchmark measures whether agents can
perform expensive, real ML training work under budget."*

---

## 6. Unresolved questions

- **[Q]** Has any agent run the full five-stage loop end-to-end, and what was the final score? Not
  documented in `docs/replays.md`, which covers single tasks only.
- **[Q]** Can an agent meaningfully exploit `extra/` to carry tooling across stages, and is that
  measured anywhere? The instruction allows it; no scoring path observes it.
- **[Q]** Would a per-stage scoring variant show whether early-stage quality predicts final quality?
  That experiment is not part of the released benchmark.
