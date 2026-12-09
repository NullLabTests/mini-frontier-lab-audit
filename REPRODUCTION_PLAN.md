# Reproduction Plan

**Subject:** What can be verified about Mini-Frontier-Lab with CPU only, and how.
**Mode:** CPU-only, free, no GPU, no paid API, no Daytona/Modal, no large checkpoints.
Tags: **[F]** fact, **[I]** interpretation, **[Q]** unresolved.

---

## 1. Dependency policy (document before installing)

**[F]** Upstream declares Python ≥ 3.12 and a git-pinned Harbor with `[daytona,modal]` extras
(`pyproject.toml:1-38`). Installing the full package pulls a heavy orchestration stack that this audit
does not need.

**Rule used here:** do not install the full package. The scoring logic is pure and can be exercised
directly, so CPU experiments use only the standard library plus `pytest`.

| Need | Dependency | Why |
|---|---|---|
| TOML parsing | `tomllib` (stdlib, Python ≥ 3.11) | Read `bars.toml`, `catalog.toml` |
| Test runner | `pytest` | Run upstream unit tests |
| Hashing/provenance | `hashlib` (stdlib) | Record input/script hashes |
| JSON | `json` (stdlib) | Synthetic Harbor result folders |

**[I]** If a Python 3.12 interpreter is available, `tomllib` is built in; no network install is
required. If only 3.11 exists, it also works. Do **not** run `pip install -e .` for these experiments:
it would attempt to resolve Harbor and its provider extras.

---

## 2. What is CPU-feasible at all

| Component | CPU-feasible? | Note |
|---|---|---|
| `scoring.py` arithmetic | **Yes** | Pure functions, no GPU |
| `bars.toml` / `catalog.toml` parsing | **Yes** | TOML only |
| Structural tests in `tests/test_tasks.py` | **Yes** | File/text inspection |
| `tests/test_wrapper.py`, `test_handoff.py`, `test_regrade.py` | **Yes** | Local folders as stand-ins |
| Task graders (`tests/test.sh`) | **Mostly no** | They load models/GPUs |
| Full task execution | **No** | 8×H100/H200 required |
| `smoke-hello`, `smoke-chain` demos | **Yes** | Bundled CPU demos |
| Final loop eval (`run_eval.py`) | **No** | Needs a trained checkpoint + vLLM |

**[F]** Every benchmark task requires 8 GPUs (`tasks/catalog.toml:1-33`, `tests/test_tasks.py:56`).
Only `smoke-hello`/`smoke-chain` and the unit tests are CPU-only.

---

## 3. Five prioritized affordable experiments

Each experiment is independently runnable and has a pre-registered pass/fail rule.

### Experiment 1 — Independent score/bar reconstruction *(recommended first)*

- **Hypothesis:** For every task and GPU type, the grader's embedded bar equals
  `frontier_level ∓ sd`, and `frontier_score` maps `start → 0.0`, `bar/level → 1.0`, `reached` true
  at/after the bar.
- **Baseline:** The values in `tasks/*/research/bars.toml` and the constants checked by
  `tests/test_tasks.py:119-188`.
- **Agent configuration:** None. A deterministic script; optionally a subagent to run it.
- **Compute budget:** < 5 CPU-minutes; no network.
- **Evaluation:** Per task × GPU type table of declared vs. recomputed bar; synthetic trials at
  `start`, `bar`, and `frontier_level`.
- **Independent verification:** Re-run the script on a second machine and diff the JSON artifact;
  hashes of inputs and script recorded.
- **Success:** zero mismatches at tolerance 1e-9; synthetic extremes give 0.0 and 1.0 exactly.
- **Failure:** any mismatch; report task, GPU type, declared value, recomputed value, source line.

### Experiment 2 — Static grader-isolation and exploitability audit

- **Hypothesis:** No `tests/` script reads agent-writable paths outside the declared artifacts, writes
  to its own reward files via agent-controlled input, calls the network, or embeds secrets.
- **Baseline:** The artifact contract in `task.toml` + `docs/running.md:19-27`.
- **Agent configuration:** None; regex/AST scan.
- **Compute budget:** < 10 CPU-minutes.
- **Evaluation:** Rule-by-rule pass/fail per task, with file:line evidence.
- **Independent verification:** Second reviewer re-checks every flagged line manually.
- **Success:** all rules pass, or every flag is explained as a false positive with evidence.
- **Failure:** a confirmed violation; file it against the task.

### Experiment 3 — Metadata and documentation consistency scan

- **Hypothesis:** `tasks/README.md`, `tasks/catalog.toml`, each `README.md`, `bars.toml`, and
  `task.toml` agree on number, clock, GPU type, metric, and direction.
- **Baseline:** `catalog.toml` as the authoritative list; `bars.toml` as the authoritative numbers.
- **Agent configuration:** None; scripted diff.
- **Compute budget:** < 5 CPU-minutes.
- **Evaluation:** Table of every field with source line and mismatch flag.
- **Independent verification:** Spot-check 10 tasks by hand and confirm the script's verdict.
- **Success:** zero mismatches, or mismatches already caught by `tests/test_tasks.py`.
- **Failure:** a mismatch the upstream tests miss — a real documentation defect.

### Experiment 4 — Handoff and regrade logic tests

- **Hypothesis:** The repository's own `tests/test_handoff.py` and `tests/test_regrade.py` pass on CPU,
  demonstrating that handoff packaging and grader-only regrade behave as documented.
- **Baseline:** The tests themselves; `src/minifrontierlab/daytona_handoff.py`, `regrade.py`.
- **Agent configuration:** None.
- **Compute budget:** < 5 CPU-minutes.
- **Evaluation:** `pytest -q tests/test_handoff.py tests/test_regrade.py`; capture output and runtime.
- **Independent verification:** Re-run in a clean virtualenv; compare pass counts.
- **Success:** all collected tests pass.
- **Failure:** any failure/error; report the traceback and whether it is environmental.

### Experiment 5 — Contamination and canary audit

- **Hypothesis:** The `harbor-canary` GUID and eval-benchmark identifiers appear only in
  non-agent-visible material, and no eval split is shipped to agents.
- **Baseline:** The data rules in `chains/full-loop/tasks/*/instruction.md:24-31`.
- **Agent configuration:** None; tree scan.
- **Compute budget:** < 5 CPU-minutes.
- **Evaluation:** Per-file classification of canary/eval references as agent-visible or not.
- **Independent verification:** Manual review of every agent-visible hit.
- **Success:** no eval data or canary text in agent-visible paths.
- **Failure:** a hit in `environment/` or `instruction.md` that exposes eval content.

---

## 4. Recommended first project

**Experiment 1 — Independent score/bar reconstruction.**

**[I]** Why: it tests the single claim everything else depends on — that a reported score means what
the README says — using only the standard library, in minutes, on any machine. It exercises the exact
`scoring.py` path that `mfl score` uses, so a mismatch is a real defect, not a synthetic one. It
produces a small, publishable, independently verifiable artifact (a per-task table plus hashes), and
it is the natural first step before any AlgoLab-style pre-registered gate
(see `ALGOLAB_INTEGRATION_PROPOSAL.md`).

**Publishable evidence:** a signed JSON + Markdown report showing, for all 29 tasks and both GPU
types, declared vs. recomputed bars and the three synthetic score points, with input/script hashes
and the upstream commit.

---

## 5. Exact command sketch (not executed in this audit)

```bash
# 0. From the repo root; record provenance
git rev-parse HEAD > /tmp/provenance.txt
python3 --version >> /tmp/provenance.txt
sha256sum src/minifrontierlab/scoring.py >> /tmp/provenance.txt

# 1. Parse and recompute (stdlib only)
python3 - <<'PY'
import tomllib, pathlib, json
root = pathlib.Path("tasks")
rows = []
for bars in sorted(root.glob("*/research/bars.toml")):
    data = tomllib.loads(bars.read_text())
    for gpu, v in data.items():
        if not isinstance(v, dict): continue
        bar = v["frontier_level"] - v["sd"] if data["direction"] == "higher" else v["frontier_level"] + v["sd"]
        rows.append({"task": bars.parent.parent.name, "gpu": gpu,
                     "level": v["frontier_level"], "sd": v["sd"], "bar": bar})
print(json.dumps(rows, indent=2))
PY

# 2. Synthetic scoring extremes against src/minifrontierlab/scoring.py
python3 - <<'PY'
import sys; sys.path.insert(0, "src")
from minifrontierlab import scoring as s
# feed start / bar / level through the same pure functions and assert 0.0 / 1.0 / reached
PY

# 3. Record results append-only
mkdir -p investigation/experiments && \
  python3 -m pytest -q tests/test_handoff.py tests/test_regrade.py | tee investigation/experiments/exp4.log
```

**[Q]** The exact function signatures in `scoring.py` must be read once before wiring step 2; this
audit read them (`rate_bar`, `at_or_beyond`, `frontier_score`) but did not execute the import.

---

## 6. Record-keeping

- Append-only file per experiment: `investigation/experiments/expN.md`.
- Each entry: timestamp, command, runtime, environment, input hashes, result, deviation, raw output.
- Never replace a failed run with a passing one; add a new entry.
- **[F]** Upstream files are not modified by any experiment in this plan.

---

## 7. Explicit non-goals

- No GPU provisioning, no Daytona/Modal, no paid APIs.
- No checkpoint downloads beyond what a task already stages (none for CPU experiments).
- No modification of upstream tasks, graders, or scoring code.
- No claim that a CPU reconstruction validates GPU *measurements*; it validates only the arithmetic
  and constants.

---

## 8. Unresolved questions

- **[Q]** Does `src/minifrontierlab/scoring.py` import cleanly without Harbor installed? It appears
  pure, but this was not executed.
- **[Q]** Are the GPU-type keys in `bars.toml` always `H100`/`H200`, or do some tasks use
  provider-specific spellings that `scoring.py` normalizes?
- **[Q]** Can `tests/test_handoff.py` run without a Daytona client? It uses local folders as stand-ins
  by design, but this was not executed.
