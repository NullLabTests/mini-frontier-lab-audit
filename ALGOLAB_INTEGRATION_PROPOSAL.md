# AlgoLab Integration Proposal

**Subject:** How Mini-Frontier-Lab relates to
[`NullLabTests/AlgoLab`](https://github.com/NullLabTests/AlgoLab), and a minimal, independently
testable experiment at the boundary.

**Constraints honored:** no code is copied between projects, nothing is integrated, and the proposed
experiment is CPU-only, free, and independently runnable.

Tags: **[F]** fact, **[I]** interpretation, **[Q]** unresolved.

---

## 1. What each project is

### Mini-Frontier-Lab (MFL)

**[F]** A GPU-scale benchmark of LLM training work for agents (`README.md`, `tasks/catalog.toml`).
29 tasks, each one 8-GPU node, scored against reproduced Frontier levels ± SD. A five-stage full loop
trains a model from random weights to an assistant (`chains/full-loop/chain.toml`). Emphasis:
expensive, realistic execution, with a separate grader and held-out evaluation.

### AlgoLab

**[F]** Per its public README and `REPRODUCIBILITY.md` (HEAD `8a6c1be2144299ce179ab185522a7e8741bd59d8`,
MIT): a bounded, reproducible research loop on CPU-only toy/KNN substrates, with fixed compute
budgets, immutable provenance, pre-registered protocols, and statistical acceptance gates. Protocols
230–237 and meta-search 241–244 are published; protocol 244 (real-workload transfer) is marked
`REJECTED_PROSPECTIVE` with q = 0.5052.

**[I]** AlgoLab optimizes for *epistemic hygiene*: pre-registration, provenance, and gates that can
reject a result. MFL optimizes for *realism at scale*: real models, real GPUs, real metrics.

---

## 2. Complementarity

| Axis | Mini-Frontier-Lab | AlgoLab | Complement |
|---|---|---|---|
| Cost | 8-GPU nodes, ~250–430 GPU-h per sweep | CPU-only | MFL is the expensive tier; AlgoLab is the cheap tier |
| Fidelity | Real training, real benchmarks | Toy/KNN substrates | MFL stresses execution; AlgoLab stresses inference |
| Statistics | SD per Frontier level | Pre-registered gates, prospective rejection | AlgoLab's discipline could harden MFL claims |
| Provenance | Pinned data, `DATA_MANIFEST.json` | Immutable provenance by design | AlgoLab is stricter |
| Loop shape | Fixed 5-stage, final-only score | Iterative research loop with gates | Different objects; not substitutes |
| Failure handling | exit-2 infra errors, ungraded counted separately | Hypothesis rejected on gate | Both value honest failure |

**[I]** They are not competitors. MFL answers *"can an agent do the expensive work?"*; AlgoLab answers
*"can a research claim survive a pre-registered statistical gate?"*. The natural boundary is to use
AlgoLab's *protocol discipline* to audit a CPU-testable slice of MFL, without touching MFL's GPU
workloads.

---

## 3. Proposed minimal experiment

**Title:** *Pre-registered reconstruction of Mini-Frontier-Lab's Frontier bars.*

**Why this is the right first boundary experiment**

- It touches MFL's most load-bearing claim (a score means what the README says) and nothing
  GPU-bound.
- It is fully CPU-only and free.
- It uses AlgoLab's *methodology* (pre-registration + provenance + a decision gate) rather than its
  code, so neither project is modified or integrated.
- Its result is falsifiable and small: a per-task table of recomputed vs. declared bars.

### 3.1 Pre-registration (written before running)

Record, before any measurement:

1. **Hypothesis H1:** For every MFL task and every GPU type in `research/bars.toml`, the grader's
   embedded bar equals `frontier_level − sd` (higher-is-better) or `frontier_level + sd`
   (lower-is-better), exactly.
2. **Hypothesis H2:** For a synthetic trial scored exactly at `frontier_level`, MFL's
   `frontier_score` is 1.0 and `reached` is true; at `start`, the score is 0.0 and `reached` is false.
3. **Hypothesis H3:** For every task, the numbers in `tasks/README.md` equal `bars.toml`.
4. **Falsifiers:** any mismatch beyond floating-point tolerance (1e-9) rejects the corresponding
   hypothesis.
5. **Decision rule:** H1–H3 are accepted only if *all* tasks pass; otherwise report every mismatch
   with task, GPU type, declared value, recomputed value, and source line.

### 3.2 Measurement procedure (no MFL code changes)

1. Parse `tasks/*/research/bars.toml` and `tasks/README.md` with a standalone script (stdlib
   `tomllib` + regex).
2. Import MFL's `rate_bar`, `at_or_beyond`, `frontier_score` from `src/minifrontierlab/scoring.py`
   as a library (read-only use; no edits).
3. Build synthetic Harbor job folders in memory:
   `result.json` with `verifier_result.rewards = {"reward": 1.0}`, and
   `verifier/metrics.json` with the metric at `start`, at `bar`, and at `frontier_level`.
4. Compute `reached` and `frontier_score` for each point.
5. Emit a JSON + Markdown artifact recording: input values, computed values, code commit of MFL,
   script hash, timestamp, and environment (Python version).

### 3.3 AlgoLab-style gate

Map the result onto AlgoLab's acceptance discipline without importing its code:

- **Immutable provenance:** hash the inputs (bars files) and the measuring script; store both hashes
  in the result artifact.
- **Pre-registered threshold:** the falsifier and tolerance are fixed in §3.1 above, before running.
- **Prospective decision:** `ACCEPT` iff H1–H3 all pass with tolerance 1e-9; otherwise
  `REJECT_WITH_EVIDENCE`, listing every mismatch.
- **No post-hoc metric changes:** if a mismatch is found, the response is a bug report, not a
  redefinition of the threshold.

### 3.4 Expected outcomes and their meaning

| Outcome | Interpretation |
|---|---|
| All pass | MFL's bar/score claim is independently reproduced on CPU; MFL's strongest documentation claim is validated. |
| Any mismatch | A concrete, citable defect in MFL's bar or documentation; file it upstream. |
| Cannot import cleanly | A packaging/reproducibility finding about MFL itself (also useful). |

### 3.5 What this experiment deliberately does **not** do

- It does not run any GPU workload.
- It does not modify MFL or AlgoLab.
- It does not claim to validate MFL's *measurements* (only its *scoring arithmetic and constants*).
- It does not treat a pass as evidence for RSI or for agent capability.

---

## 4. Optional second experiment (only if the first passes)

**Title:** *Static grader-isolation audit under a pre-registered rubric.*

Pre-register a checklist (network calls in `tests/`, reads of agent-writable paths, writes to reward
files, secrets, held-out-data references), scan every `tasks/*/tests/` and
`chains/*/tasks/*/tests/`, and report pass/fail per rule. This is CPU-only and produces a security
artifact complementary to MFL's own `tests/test_tasks.py`.

**[I]** Keep this second because it is a weaker test of MFL's central claim and more likely to produce
false positives from static analysis.

---

## 5. Non-goals and cautions

- **[I]** Do **not** interpret AlgoLab's protocol 244 rejection (q = 0.5052) as evidence about MFL.
  It means one specific real-workload transfer hypothesis failed under AlgoLab's gate; MFL's tasks
  were not that workload.
- **[I]** Do **not** merge the two harnesses. MFL depends on Harbor, Daytona/Modal, and 8-GPU nodes;
  AlgoLab is CPU-only. Coupling them would import cost and fragility into AlgoLab and import
  unproven statistical gates into MFL.
- **[F]** AlgoLab's MIT license and MFL's MIT license permit independent reimplementation of the
  ideas above; this proposal copies no code from either.

---

## 6. Unresolved questions

- **[Q]** Does AlgoLab already have a protocol that consumes external, non-toy result artifacts? If
  so, the experiment could reuse its reporting format without code sharing.
- **[Q]** Is MFL's `scoring.py` importable without pulling Harbor's heavy optional dependencies?
  `pyproject.toml` suggests `scoring` is pure stdlib + TOML, but this was not executed.
- **[Q]** Would the MFL authors accept a bar-mismatch bug report from an external audit? No process
  for external findings is documented in the audited tree.
