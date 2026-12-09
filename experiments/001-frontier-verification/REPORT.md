# Experiment 001 — Independent Frontier Verification

**Verdict: ACCEPTED**

- Upstream: `facebookresearch/Mini-Frontier-Lab` @ `25de3af9be9063bb77c331ea509b99431908ed85`
- Audit repo commit: `untracked working copy (published separately)`
- Python: `3.14.2` on `Linux-6.8.0-1070-azure-x86_64-with-glibc2.39`
- Script SHA-256: `89a054657f3d31a89e16f707809d15376fea4c2077c447b8e1691a3a910ab1ad`
- Executed: `2026-12-09T03:26:36.821156+00:00` in `0.67` s
- Command: `investigation/experiments/001-frontier-verification/run_experiment.py --upstream /workspaces/Mini-Frontier-Lab`

This experiment validates the benchmark's measurement machinery only. It makes no claim
about agent research capability or recursive self-improvement.

## Pre-registered hypotheses

| ID | Hypothesis | Result |
|---|---|---|
| H1 | Embedded grader thresholds equal the declared `frontier_level ∓ sd − offset` | PASS |
| H2 | Independent arithmetic agrees with upstream within 1e-09 | PASS |
| H3 | Documentation and task configuration are consistent | PASS |

## Coverage

- Tasks: 29 (expected 29).
- H1 checks (task × GPU): 40.
- H2 comparisons: 1240; maximum absolute difference: 9.992e-16.
- H3 checks: 109.
- Synthetic trials scored by both implementations: 400.

## H1 — Embedded thresholds

All embedded thresholds matched their declared bars exactly.

- PASS: 40 / 40
- NOTE (expected value present, plus additional embedded values): 0
- FAIL: 0   INCONCLUSIVE: 0

## H2 — Independent vs upstream arithmetic

No disagreement above 1e-09. Maximum observed absolute difference: 9.992e-16.

- Comparisons: 1240   Disagreements: 0

## H3 — Documentation and configuration

All documentation and configuration checks passed.

- PASS: 109 / 109
- FAIL: 0   INCONCLUSIVE: 0

## Discrepancies

None found.

## Provenance

```json
{
  "upstream_commit_sha": "25de3af9be9063bb77c331ea509b99431908ed85",
  "audit_commit_sha": "untracked working copy (published separately)",
  "python": "3.14.2",
  "platform": "Linux-6.8.0-1070-azure-x86_64-with-glibc2.39",
  "test_runner": "pytest 9.2.0",
  "timestamp": "2026-12-09T03:26:36.821156+00:00",
  "duration_sec": 0.667,
  "argv": [
    "investigation/experiments/001-frontier-verification/run_experiment.py",
    "--upstream",
    "/workspaces/Mini-Frontier-Lab"
  ],
  "scripts": {
    "independent_scorer.py": "72a14da54eba91478574ca581cac4628a2eebdf91c6603069c7c6ba8d0d80ee6",
    "run_experiment.py": "89a054657f3d31a89e16f707809d15376fea4c2077c447b8e1691a3a910ab1ad",
    "protocol.md": "aafd5023c85efe211399be86c339e75acb887ec8914b1c8c73937e50eb3918f9"
  }
}
```

Input files hashed: 94; see `checksums.json`.

## Reproduction

```bash
python3 -m pytest experiments/001-frontier-verification/tests -q
python3 experiments/001-frontier-verification/run_experiment.py \
  --upstream /path/to/Mini-Frontier-Lab
```
