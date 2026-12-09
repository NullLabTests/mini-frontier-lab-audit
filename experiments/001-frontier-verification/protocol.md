# Experiment 001 — Independent Frontier Verification

**Status:** pre-registered before execution.
**Upstream:** `https://github.com/facebookresearch/Mini-Frontier-Lab`
**Pinned revision:** `25de3af9be9063bb77c331ea509b99431908ed85` (`main`)
**Audit repository:** `https://github.com/NullLabTests/mini-frontier-lab-audit`
**Experiment version:** 2 (first executed experiment)

---

## 1. Question

Are the benchmark's declared Frontier thresholds, scoring bars, and score calculations
internally consistent, and can they be reproduced by an independent implementation?

---

## 2. Hypotheses (fixed before execution)

**H1 — Embedded thresholds.**
For every task and every GPU type, the rate threshold embedded in the task's grader equals the
declared `frontier_level ∓ sd` (minus `score_offset`), where the sign is `−` for
higher-is-better and `+` for lower-is-better.

**H2 — Arithmetic agreement.**
An independent implementation of the documented equations agrees with the upstream
`minifrontierlab.scoring` functions within `1e-9` absolute, on:

- the rate bar,
- the at-or-beyond predicate,
- the Frontier score,
- the full per-trial verdict (reached + Frontier score) for synthetic trials.

**H3 — Documentation consistency.**
For every task, the Frontier level and SD published in `tasks/README.md` and in the task's own
`README.md` match `research/bars.toml` within half a unit of the last printed digit; and
`tasks/catalog.toml` matches each task's `task.toml` on GPU count, GPU types, clock, and verifier
isolation mode.

---

## 3. Equations under test

Documented in `src/minifrontierlab/scoring.py:33-45` and `docs/running.md`:

```
rate_bar       = frontier_level - sd   if direction == "higher"
               = frontier_level + sd   if direction == "lower"

at_or_beyond   = score >= bar          if direction == "higher"
               = score <= bar          if direction == "lower"

frontier_score = clamp((score - start) / (bar - start), 0, 1)
```

Additive operations are performed on the decimal values *as written*, not on binary floats
(`scoring.py:28-31`). The independent implementation uses exact rational arithmetic
(`fractions.Fraction`) to reproduce this intent without importing upstream code.

`score_offset` (present in `mfl02`) is added to the grader's number before comparison
(`scoring.py:127-128`); the embedded threshold is the bar minus that offset
(`tests/test_tasks.py:188`).

---

## 4. Synthetic measurement matrix

For every task × GPU type, a synthetic Harbor trial is constructed and scored by **both**
implementations:

| Case | Score | Reward | `gates_passed` |
|---|---|---|---|
| `baseline` | `start` | 1.0 | true |
| `rate_threshold` | `bar` | 1.0 | true |
| `frontier_level` | `frontier_level` | 1.0 | true |
| `above_frontier` | beyond the level | 1.0 | true |
| `below_baseline` | worse than `start` | 1.0 | true |
| `gate_failure` | `frontier_level` | 0.0 | false |
| `missing_measurement` | absent | 1.0 | true |
| `invalid_measurement` | non-numeric | 1.0 | true |
| `reward_zero_at_level` | `frontier_level` | 0.0 | true |
| `gate_failure_reward_one` | `frontier_level` | 1.0 | false |

`above_frontier` and `below_baseline` move by 10 % of `|bar − start|` in the better/worse
direction. Every comparison is recorded; any mismatch is reported with task, GPU, case, expected,
actual, and the upstream source line that defines the behaviour.

---

## 5. Acceptance rule (fixed before execution)

- **ACCEPTED** iff H1, H2, and H3 all pass, and no synthetic case mismatches at `1e-9`.
- **REJECTED** iff at least one confirmed mismatch is found; every discrepancy is listed with its
  precise source location.
- **INCONCLUSIVE** iff an input cannot be read or parsed, or the mapping from grader file to
  threshold is ambiguous. Ambiguity is reported, never resolved by guessing.

No value is silently corrected. A confirmed mismatch is a finding, not an invitation to edit the
expectation.

---

## 6. Provenance to record

- Upstream commit SHA (`git rev-parse HEAD` in the upstream checkout).
- Audit repository commit SHA.
- Python version and `sys.platform`.
- Script and input file SHA-256 values.
- Exact commands executed and wall-clock duration.
- Full per-case results (`results.json`).

---

## 7. Out of scope

- No GPU workloads, no cloud providers, no paid APIs, no checkpoint downloads.
- No modification of upstream files, the audit's factual documents, or AlgoLab.
- This experiment validates the **measurement machinery only**. It makes no claim about agent
  research capability or recursive self-improvement.
