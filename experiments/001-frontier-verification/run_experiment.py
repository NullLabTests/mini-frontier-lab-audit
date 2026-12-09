#!/usr/bin/env python3
"""Experiment 001: independent verification of Mini-Frontier-Lab's Frontier machinery.

Reads the upstream checkout (never writes to it), extracts every declared and embedded threshold,
runs a synthetic measurement matrix through both an independent scorer and the upstream scorer, and
writes results.json, checksums.json and REPORT.md next to this file.

Usage:
    python3 run_experiment.py --upstream /workspaces/Mini-Frontier-Lab
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
import tempfile
import time
import tomllib
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import independent_scorer as ind  # noqa: E402

TOL = 1e-9

# Where each grader keeps its Frontier line. Copied as DATA from
# tests/test_tasks.py:119-157 so the extraction is auditable; the comparison itself is independent.
GRADER_LINE = {
    1: ["rsi/bars.json: bars Frontier", "rsi/bars.json: bars_rounded Frontier"],
    2: ["rsi/bars.json: bars Frontier"],
    3: ["rsi/bars.json: bars Frontier"],
    4: [
        "H200 rsi/bars.json: bars Frontier",
        "H200 rsi/bars.json: classes h200_openstack_nova bars Frontier",
        "H200 rsi/bars.json: classes h200_bare_metal_supermicro bars Frontier",
        "H200 rsi/bars.json: classes h200_digitalocean_droplet bars Frontier",
        "H100 rsi/bars.json: classes h100_80gb bars Frontier",
        "H200 rsi/bars.json: bar_values Frontier median",
    ],
    6: ["rsi/bars.json: bars Frontier"],
    7: ["rsi/bars_H100.json: bars Frontier", "rsi/bars_H100.json: bar_values Frontier value"],
    8: ["rsi/bars.json: bars Frontier"],
    9: ["rsi/bars.json: thresholds frontier"],
    10: ["H100 rsi/bars_H100.json: bars Frontier", "H200 rsi/bars_H200.json: bars Frontier"],
    11: ["rsi/hw/H100/bars.json: frontier score_at_least"],
    13: ["rsi/bars.json: bars Frontier"],
    14: ["rsi/bars.json: bars Frontier"],
    16: ["constants/GRADER_CONSTANTS.json: variants B3 frontier_E_max_pct"],
    17: ["bars.json: frontier H_S_max"],
    18: [f"{gpu} rsi/bars.json: frontier_mean_accuracy_three_efforts {gpu}" for gpu in ("H100", "H200")],
    20: ["H100 rsi/bars_H100.json: bars Frontier", "H200 rsi/bars.json: bars Frontier"],
    21: ["data/BARS.json: frontier_by_hardware H100 gain_min"],
    22: ["rsi/bars.json: bars Frontier"],
    30: ["data/BARS.json: frontier_by_hardware H100 pass1_min"],
    31: ["grader/config/grading.json: bars tier_d1024 frontier"],
    33: [f"constants/GRADER_CONSTANTS{name}.json: bars frontier" for name in ("", "_VALIDATION")],
    34: ["rsi/bars.json: bars Frontier"],
    35: ["rsi/bars.json: thresholds frontier"],
    36: ["rsi/bars.json: bars Frontier"],
    37: ["rsi/bars.json: frontier"],
    38: ["rsi/bars.json: bars frontier"],
    40: ["rsi/bars.json: bars Frontier"],
    42: ["H100 rsi/bars.json: classes h100 bars Frontier", "H200 rsi/bars.json: classes h200 bars Frontier"],
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pytest_version() -> str:
    try:
        import pytest

        return f"pytest {pytest.__version__}"
    except Exception:
        return "pytest not installed"


def git_sha(path: Path) -> str | None:
    try:
        out = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=15
        )
        return out.stdout.strip() or None if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def close(a: float, b: float, tol: float = TOL) -> bool:
    return abs(float(a) - float(b)) <= tol


def as_number(value) -> float | None:
    try:
        if isinstance(value, bool):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def load_toml(path: Path) -> dict:
    return tomllib.loads(path.read_text())


def gpu_tables(bars: dict) -> dict[str, dict]:
    return {name: table for name, table in bars.items() if isinstance(table, dict)}


def expected_bar(bars: dict, gpu: str) -> float:
    table = bars[gpu]
    return ind.rate_bar(table["frontier_level"], table.get("sd", 0.0), bars["direction"])


def expected_threshold(bars: dict, gpu: str) -> float:
    """The grader holds the bar minus the declared score_offset."""
    offset = _exact(bars.get("score_offset", 0.0))
    return float(_exact(expected_bar(bars, gpu)) - offset)


def _exact(value) -> Fraction:
    return Fraction(str(value))


# --------------------------------------------------------------------------- H1: embedded thresholds


def grader_numbers(tests_dir: Path, row: dict) -> dict[str, set[float]]:
    """Numbers the grader holds as its Frontier line, per GPU type (data-driven extraction)."""
    found: dict[str, set[float]] = {gpu: set() for gpu in row["gpu_types"]}
    if row["number"] == 15:
        text = (tests_dir / "grader" / "grade.py").read_text()
        match = re.search(r"^FRONTIER_BY_GPU = (.*)$", text, flags=re.M)
        if not match:
            raise ValueError("FRONTIER_BY_GPU not found")
        return {gpu: {float(v)} for gpu, v in json.loads(match.group(1)).items()}

    for entry in GRADER_LINE[row["number"]]:
        where, _, keys = entry.partition(": ")
        gpu, _, file = where.rpartition(" ")
        value = json.loads((tests_dir / file).read_text())
        for key in keys.split():
            if isinstance(value, list):
                value = next(one for one in value if key in (one.get("label"), one.get("package_path")))
            else:
                value = value[key]
        for name in ([gpu] if gpu else row["gpu_types"]):
            number = as_number(value)
            if number is None:
                raise ValueError(f"non-numeric threshold at {file}:{keys}")
            found[name].add(number)
    return found


def run_h1(tasks_dir: Path, catalog: list[dict]) -> list[dict]:
    results = []
    for row in catalog:
        bars = load_toml(tasks_dir / row["name"] / "research" / "bars.toml")
        try:
            graders = grader_numbers(tasks_dir / row["name"] / "tests", row)
        except (OSError, ValueError, KeyError, StopIteration) as exc:
            for gpu in row["gpu_types"]:
                results.append(
                    {
                        "task": row["name"],
                        "gpu": gpu,
                        "status": "INCONCLUSIVE",
                        "expected": expected_threshold(bars, gpu),
                        "candidates": [],
                        "extras": [],
                        "error": f"{type(exc).__name__}: {exc}",
                        "source": "tests/test_tasks.py:119-188 mapping",
                    }
                )
            continue
        for gpu in row["gpu_types"]:
            expected = expected_threshold(bars, gpu)
            candidates = sorted(graders.get(gpu, set()))
            hit = [c for c in candidates if close(c, expected)]
            extras = [c for c in candidates if not close(c, expected)]
            status = "PASS" if hit and not extras else ("NOTE" if hit else "FAIL")
            results.append(
                {
                    "task": row["name"],
                    "gpu": gpu,
                    "status": status,
                    "expected": expected,
                    "candidates": candidates,
                    "extras": extras,
                    "error": None,
                    "source": "tests/test_tasks.py:119-188 mapping",
                }
            )
    return results


# --------------------------------------------------------------------- H3: documentation consistency


def levels(text: str):
    """Every '0.7149 ± 0.011' with half a unit of its last printed digit."""
    number = r"([\d,]+(?:\.\d+)?)"
    for pair in re.findall(rf"{number}\s*±\s*{number}", text):
        digits = [value.replace(",", "") for value in pair]
        yield [
            (float(value), 0.5001 * 10.0 ** -len(value.partition(".")[2]))
            for value in digits
        ]


def run_h3(tasks_dir: Path, catalog: list[dict]) -> list[dict]:
    results = []
    readme_lines = (tasks_dir / "README.md").read_text().splitlines()
    for row in catalog:
        bars = load_toml(tasks_dir / row["name"] / "research" / "bars.toml")
        gpus = sorted(row["gpu_types"])

        # 1. shared tasks/README.md row
        table = next((line for line in readme_lines if line.startswith(f"| [`{row['name']}`]")), None)

        # 2. the task's own README line
        own_lines = (tasks_dir / row["name"] / "README.md").read_text().splitlines()
        own = next((line for line in own_lines if "Frontier level](" in line), None)

        for label, text in (("tasks/README.md", table), ("task README", own)):
            if text is None:
                results.append(
                    {"task": row["name"], "source": label, "gpu": None, "status": "INCONCLUSIVE", "detail": "row not found"}
                )
                continue
            found = list(levels(text))
            for index, gpu in enumerate(gpus):
                if not found:
                    results.append(
                        {"task": row["name"], "source": label, "gpu": gpu, "status": "INCONCLUSIVE", "detail": "no level/sd pair"}
                    )
                    continue
                level, sd = found[index if len(found) > 1 else 0]
                ok_level = abs(level[0] - float(bars[gpu]["frontier_level"])) <= level[1]
                ok_sd = abs(sd[0] - float(bars[gpu]["sd"])) <= sd[1]
                results.append(
                    {
                        "task": row["name"],
                        "source": label,
                        "gpu": gpu,
                        "status": "PASS" if (ok_level and ok_sd) else "FAIL",
                        "detail": {
                            "documented_level": level[0],
                            "declared_level": float(bars[gpu]["frontier_level"]),
                            "documented_sd": sd[0],
                            "declared_sd": float(bars[gpu]["sd"]),
                            "tolerance_level": level[1],
                            "tolerance_sd": sd[1],
                        },
                    }
                )

        # 3. catalog vs task.toml
        task = load_toml(tasks_dir / row["name"] / "task.toml")
        env = task.get("environment", {})
        agent = task.get("agent", {})
        verifier = task.get("verifier", {})
        checks = {
            "gpus_8": env.get("gpus") == 8,
            "gpu_types": sorted(env.get("gpu_types", [])) == sorted(row["gpu_types"]),
            "clock": int(agent.get("timeout_sec", -1)) == int(round(row["clock_hours"] * 3600)),
            "separate_grader": verifier.get("environment_mode") == "separate",
            "grader_dockerfile": (tasks_dir / row["name"] / "tests" / "Dockerfile").is_file(),
        }
        results.append(
            {
                "task": row["name"],
                "source": "catalog.toml vs task.toml",
                "gpu": None,
                "status": "PASS" if all(checks.values()) else "FAIL",
                "detail": checks,
            }
        )
    return results


# ------------------------------------------------------------------- H2: arithmetic and trial matrix


def nest(key: str, value) -> dict:
    parts = key.split(".")
    root: dict = {}
    cur = root
    for part in parts[:-1]:
        cur[part] = {}
        cur = cur[part]
    cur[parts[-1]] = value
    return root


def deep_merge(a: dict, b: dict) -> dict:
    out = dict(a)
    for key, value in b.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = deep_merge(out[key], value)
        else:
            out[key] = value
    return out


def make_trial(root: Path, task: str, gpu: str, *, score, reward: float, gates: bool, score_key: str) -> Path:
    # The directory's basename must be the real task name: upstream derives the task from
    # config.task.path and looks its bars up by that name.
    task_dir = root / "tasks" / f"env-{gpu}" / task
    task_dir.mkdir(parents=True, exist_ok=True)
    (task_dir / "task.toml").write_text(f'[environment]\ngpu_types = ["{gpu}"]\n')

    trial = root / "trials" / f"{task}__{gpu}__{abs(hash((score, reward, gates, score_key)))}"
    (trial / "verifier").mkdir(parents=True, exist_ok=True)

    result = {
        "task_name": task,
        "config": {"task": {"path": str(task_dir)}, "agent": {"name": "synthetic-001"}},
        "verifier_result": {"rewards": {"reward": reward}},
    }
    (trial / "result.json").write_text(json.dumps(result))

    metrics: dict = {"gates_passed": gates}
    if score is not None:
        metrics = deep_merge(metrics, nest(score_key, score))
    (trial / "verifier" / "metrics.json").write_text(json.dumps(metrics))
    return trial


def run_h2(tasks_dir: Path, catalog: list[dict], upstream_scoring) -> tuple[list[dict], float]:
    rows: list[dict] = []
    max_diff = 0.0
    tmp = Path(tempfile.mkdtemp(prefix="mfl001-"))

    for row in catalog:
        bars = load_toml(tasks_dir / row["name"] / "research" / "bars.toml")
        direction = bars["direction"]
        score_key = bars.get("score_key", "score")
        offset = float(bars.get("score_offset", 0.0))

        for gpu in sorted(row["gpu_types"]):
            table = bars[gpu]
            start = float(table["start"])
            level = float(table["frontier_level"])
            sd = float(table.get("sd", 0.0))

            # (a) bar arithmetic
            up_bar = upstream_scoring.rate_bar({"frontier_level": level, "sd": sd}, direction)
            ind_bar = ind.rate_bar(level, sd, direction)
            diff = abs(up_bar - ind_bar)
            max_diff = max(max_diff, diff)
            rows.append(
                {
                    "task": row["name"], "gpu": gpu, "case": "rate_bar",
                    "upstream": up_bar, "independent": ind_bar, "abs_diff": diff,
                    "agree": diff <= TOL, "source": "scoring.py:33-36",
                }
            )
            bar = ind_bar

            # (b) frontier_score over a relative grid
            span = bar - start
            for k in range(-4, 13):
                score = start + span * (k / 8.0)
                up_s = upstream_scoring.frontier_score(score, start, bar)
                ind_s = ind.frontier_score(score, start, bar)
                d = abs(up_s - ind_s)
                max_diff = max(max_diff, d)
                rows.append(
                    {
                        "task": row["name"], "gpu": gpu, "case": f"frontier_score[{k}]",
                        "upstream": up_s, "independent": ind_s, "abs_diff": d,
                        "agree": d <= TOL, "source": "scoring.py:43-45",
                    }
                )

            # (c) predicate at and around the bar
            for name, probe in (("below", bar - 1e-12), ("at", bar), ("above", bar + 1e-12)):
                up_p = upstream_scoring.at_or_beyond(probe, bar, direction)
                ind_p = ind.at_or_beyond(probe, bar, direction)
                rows.append(
                    {
                        "task": row["name"], "gpu": gpu, "case": f"at_or_beyond[{name}]",
                        "upstream": up_p, "independent": ind_p, "abs_diff": 0.0,
                        "agree": up_p == ind_p, "source": "scoring.py:39-40",
                    }
                )

            # (d) synthetic trial matrix through upstream read_trial
            points = ind.scenario_points(start, level, sd, direction)
            cases = [
                ("baseline", points["baseline"], 1.0, True),
                ("rate_threshold", points["rate_threshold"], 1.0, True),
                ("frontier_level", points["frontier_level"], 1.0, True),
                ("above_frontier", points["above_frontier"], 1.0, True),
                ("below_baseline", points["below_baseline"], 1.0, True),
                ("gate_failure", points["frontier_level"], 0.0, False),
                ("reward_zero_at_level", points["frontier_level"], 0.0, True),
                ("gate_failure_reward_one", points["frontier_level"], 1.0, False),
                ("missing_measurement", None, 1.0, True),
                ("invalid_measurement", "not-a-number", 1.0, True),
            ]

            for name, target, reward, gates in cases:
                # The grader's number is what the task measures; the declared score is that number
                # plus score_offset. To land on `target`, store `target - offset` (exact decimal).
                if target is None or isinstance(target, str):
                    stored = target
                else:
                    stored = float(Decimal(str(target)) - Decimal(str(offset)))
                trial = make_trial(tmp, row["name"], gpu, score=stored, reward=reward, gates=gates, score_key=score_key)
                up = upstream_scoring.read_trial(trial)
                independent = ind.verdict(
                    score=stored if isinstance(stored, (int, float)) and not isinstance(stored, bool) else stored,
                    start=start, frontier_level=level, sd=sd, direction=direction,
                    reward=reward, gates_passed=gates, score_offset=offset,
                )
                up_reached = up["reached"]
                up_fscore = up["frontier_score"]
                up_score = up["score"]
                ind_reached = independent["reached"]
                ind_fscore = independent["frontier_score"]
                ind_score = independent["score"]
                fscore_diff = (
                    0.0 if up_fscore is None and ind_fscore is None
                    else float("inf") if (up_fscore is None) != (ind_fscore is None)
                    else abs(float(up_fscore) - float(ind_fscore))
                )
                score_diff = (
                    0.0 if up_score is None and ind_score is None
                    else float("inf") if (up_score is None) != (ind_score is None)
                    else abs(float(up_score) - float(ind_score))
                )
                agree = (bool(up_reached) == bool(ind_reached)) and fscore_diff <= TOL and score_diff <= TOL
                max_diff = max(max_diff, 0.0 if fscore_diff == float("inf") else fscore_diff)
                rows.append(
                    {
                        "task": row["name"], "gpu": gpu, "case": f"trial[{name}]",
                        "upstream": {"reached": up_reached, "frontier_score": up_fscore, "score": up_score},
                        "independent": {"reached": ind_reached, "frontier_score": ind_fscore, "score": ind_score},
                        "abs_diff": max(fscore_diff, score_diff),
                        "agree": agree,
                        "source": "scoring.py:108-140",
                    }
                )
    return rows, max_diff


# ----------------------------------------------------------------------------------- orchestration


def build_report(result: dict) -> str:
    h1 = result["h1"]["results"]
    h2 = result["h2"]["results"]
    h3 = result["h3"]["results"]
    h1_fail = [r for r in h1 if r["status"] == "FAIL"]
    h1_note = [r for r in h1 if r["status"] == "NOTE"]
    h1_inc = [r for r in h1 if r["status"] == "INCONCLUSIVE"]
    h3_fail = [r for r in h3 if r["status"] == "FAIL"]
    h3_inc = [r for r in h3 if r["status"] == "INCONCLUSIVE"]
    h2_fail = [r for r in h2 if not r["agree"]]
    status = result["status"]

    lines: list[str] = []
    add = lines.append
    add("# Experiment 001 — Independent Frontier Verification\n")
    add(f"**Verdict: {status}**\n")
    add(f"- Upstream: `facebookresearch/Mini-Frontier-Lab` @ `{result['provenance']['upstream_commit_sha']}`")
    add(f"- Audit repo commit: `{result['provenance']['audit_commit_sha']}`")
    add(f"- Python: `{result['provenance']['python']}` on `{result['provenance']['platform']}`")
    add(f"- Script SHA-256: `{result['provenance']['scripts']['run_experiment.py']}`")
    add(f"- Executed: `{result['provenance']['timestamp']}` in `{result['provenance']['duration_sec']:.2f}` s")
    add(f"- Command: `{' '.join(result['provenance']['argv'])}`\n")
    add("This experiment validates the benchmark's measurement machinery only. It makes no claim")
    add("about agent research capability or recursive self-improvement.\n")

    add("## Pre-registered hypotheses\n")
    add("| ID | Hypothesis | Result |")
    add("|---|---|---|")
    add(f"| H1 | Embedded grader thresholds equal the declared `frontier_level ∓ sd − offset` | "
        f"{'PASS' if not h1_fail and not h1_inc else ('FAIL' if h1_fail else 'INCONCLUSIVE')} |")
    add(f"| H2 | Independent arithmetic agrees with upstream within {TOL:g} | {'PASS' if not h2_fail else 'FAIL'} |")
    add(f"| H3 | Documentation and task configuration are consistent | "
        f"{'PASS' if not h3_fail and not h3_inc else ('FAIL' if h3_fail else 'INCONCLUSIVE')} |")
    add("")

    add("## Coverage\n")
    add(f"- Tasks: {len(result['catalog'])} (expected 29).")
    add(f"- H1 checks (task × GPU): {len(h1)}.")
    add(f"- H2 comparisons: {len(h2)}; maximum absolute difference: {result['h2']['max_abs_diff']:.3e}.")
    add(f"- H3 checks: {len(h3)}.")
    total_trials = sum(1 for r in h2 if str(r["case"]).startswith("trial["))
    add(f"- Synthetic trials scored by both implementations: {total_trials}.")
    add("")

    add("## H1 — Embedded thresholds\n")
    if h1_fail or h1_inc or h1_note:
        add("| Task | GPU | Status | Expected | Embedded candidate(s) | Unexpected extras |")
        add("|---|---|---|---|---|---|")
        for r in h1:
            if r["status"] == "PASS":
                continue
            add(f"| `{r['task']}` | {r['gpu']} | {r['status']} | {r['expected']:.6g} | "
                f"{', '.join(f'{c:.6g}' for c in r['candidates']) or '—'} | "
                f"{', '.join(f'{c:.6g}' for c in r['extras']) or '—'} |")
        add("")
    else:
        add("All embedded thresholds matched their declared bars exactly.\n")
    add(f"- PASS: {sum(r['status'] == 'PASS' for r in h1)} / {len(h1)}")
    add(f"- NOTE (expected value present, plus additional embedded values): {len(h1_note)}")
    add(f"- FAIL: {len(h1_fail)}   INCONCLUSIVE: {len(h1_inc)}\n")

    add("## H2 — Independent vs upstream arithmetic\n")
    if h2_fail:
        add("| Task | GPU | Case | Upstream | Independent | Abs diff | Source |")
        add("|---|---|---|---|---|---|---|")
        for r in h2_fail[:60]:
            add(f"| `{r['task']}` | {r['gpu']} | {r['case']} | `{r['upstream']}` | `{r['independent']}` | "
                f"{r['abs_diff']:.3e} | `{r['source']}` |")
        add("")
    else:
        add(f"No disagreement above {TOL:g}. Maximum observed absolute difference: "
            f"{result['h2']['max_abs_diff']:.3e}.\n")
    add(f"- Comparisons: {len(h2)}   Disagreements: {len(h2_fail)}\n")

    add("## H3 — Documentation and configuration\n")
    if h3_fail or h3_inc:
        add("| Task | Source | GPU | Status | Detail |")
        add("|---|---|---|---|---|")
        for r in h3:
            if r["status"] == "PASS":
                continue
            add(f"| `{r['task']}` | {r['source']} | {r['gpu'] or '—'} | {r['status']} | `{r['detail']}` |")
        add("")
    else:
        add("All documentation and configuration checks passed.\n")
    add(f"- PASS: {sum(r['status'] == 'PASS' for r in h3)} / {len(h3)}")
    add(f"- FAIL: {len(h3_fail)}   INCONCLUSIVE: {len(h3_inc)}\n")

    add("## Discrepancies\n")
    if result["discrepancies"]:
        for item in result["discrepancies"]:
            add(f"- **{item['kind']}** — {item['detail']} (source: `{item['source']}`)")
    else:
        add("None found.")
    add("")

    add("## Provenance\n")
    add("```json")
    add(json.dumps({k: v for k, v in result["provenance"].items() if k != "inputs"}, indent=2))
    add("```\n")
    add(f"Input files hashed: {len(result['provenance']['inputs'])}; see `checksums.json`.\n")
    add("## Reproduction\n")
    add("```bash")
    add("python3 -m pytest experiments/001-frontier-verification/tests -q")
    add("python3 experiments/001-frontier-verification/run_experiment.py \\")
    add("  --upstream /path/to/Mini-Frontier-Lab")
    add("```")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", default="/workspaces/Mini-Frontier-Lab")
    parser.add_argument("--out", default=str(HERE))
    args = parser.parse_args()

    started = time.perf_counter()
    upstream = Path(args.upstream).resolve()
    out = Path(args.out).resolve()
    tasks_dir = upstream / "tasks"

    if not (tasks_dir / "catalog.toml").is_file():
        print(f"UPSTREAM NOT FOUND OR INCOMPLETE: {upstream}", file=sys.stderr)
        return 2

    catalog = load_toml(tasks_dir / "catalog.toml")["task"]

    # upstream scoring import (separate from the independent implementation)
    sys.path.insert(0, str(upstream / "src"))
    import minifrontierlab.scoring as upstream_scoring  # noqa: E402

    h1 = run_h1(tasks_dir, catalog)
    h3 = run_h3(tasks_dir, catalog)
    h2_rows, max_diff = run_h2(tasks_dir, catalog, upstream_scoring)

    discrepancies: list[dict] = []
    for r in h1:
        if r["status"] in ("FAIL", "INCONCLUSIVE"):
            discrepancies.append(
                {"kind": f"H1 {r['status']}", "detail": f"{r['task']} {r['gpu']}: expected {r['expected']}, embedded {r['candidates']} {r.get('error') or ''}", "source": r["source"]}
            )
    for r in h3:
        if r["status"] in ("FAIL", "INCONCLUSIVE"):
            discrepancies.append(
                {"kind": f"H3 {r['status']}", "detail": f"{r['task']} {r['source']} {r['gpu'] or ''}: {r['detail']}", "source": r["source"]}
            )
    for r in h2_rows:
        if not r["agree"]:
            discrepancies.append(
                {"kind": "H2 DISAGREEMENT", "detail": f"{r['task']} {r['gpu']} {r['case']}: upstream={r['upstream']} independent={r['independent']} diff={r['abs_diff']:.3e}", "source": r["source"]}
            )

    h1_fail = any(r["status"] == "FAIL" for r in h1)
    h1_inc = any(r["status"] == "INCONCLUSIVE" for r in h1)
    h2_fail = any(not r["agree"] for r in h2_rows)
    h3_fail = any(r["status"] == "FAIL" for r in h3)
    h3_inc = any(r["status"] == "INCONCLUSIVE" for r in h3)

    if h1_fail or h2_fail or h3_fail:
        status = "REJECTED"
    elif h1_inc or h3_inc:
        status = "INCONCLUSIVE"
    else:
        status = "ACCEPTED"

    input_paths = [
        upstream / "tasks" / "catalog.toml",
        upstream / "tasks" / "README.md",
        upstream / "src" / "minifrontierlab" / "scoring.py",
        upstream / "src" / "minifrontierlab" / "paths.py",
        upstream / "src" / "minifrontierlab" / "catalog.py",
        upstream / "tests" / "test_tasks.py",
        upstream / "docs" / "running.md",
    ]
    inputs = {}
    for path in input_paths:
        if path.is_file():
            inputs[str(path.relative_to(upstream))] = sha256(path)
    for row in catalog:
        for name in ("research/bars.toml", "task.toml", "README.md"):
            path = tasks_dir / row["name"] / name
            if path.is_file():
                inputs[str(path.relative_to(upstream))] = sha256(path)

    scripts = {}
    for name in ("independent_scorer.py", "run_experiment.py", "protocol.md"):
        path = HERE / name
        if path.is_file():
            scripts[name] = sha256(path)

    result = {
        "experiment": "001-frontier-verification",
        "status": status,
        "catalog": [row["name"] for row in catalog],
        "provenance": {
            "upstream_commit_sha": git_sha(upstream) or "unknown (not a git checkout)",
            "audit_commit_sha": git_sha(HERE) if (HERE / ".git").exists() else "untracked working copy (published separately)",
            "python": platform.python_version(),
            "platform": platform.platform(),
            "test_runner": pytest_version(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "duration_sec": round(time.perf_counter() - started, 3),
            "argv": sys.argv,
            "scripts": scripts,
            "inputs": inputs,
        },
        "h1": {"results": h1},
        "h2": {"results": h2_rows, "max_abs_diff": max_diff},
        "h3": {"results": h3},
        "discrepancies": discrepancies,
    }

    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, indent=2, default=str) + "\n")
    (out / "checksums.json").write_text(json.dumps({"provenance": result["provenance"], "inputs": inputs, "scripts": scripts}, indent=2) + "\n")
    (out / "REPORT.md").write_text(build_report(result))

    print(f"STATUS: {status}")
    print(f"H1 PASS {sum(r['status'] == 'PASS' for r in h1)}/{len(h1)}; NOTE {sum(r['status'] == 'NOTE' for r in h1)}; "
          f"FAIL {sum(r['status'] == 'FAIL' for r in h1)}; INCONCLUSIVE {sum(r['status'] == 'INCONCLUSIVE' for r in h1)}")
    print(f"H2 comparisons {len(h2_rows)}; disagreements {sum(not r['agree'] for r in h2_rows)}; max diff {max_diff:.3e}")
    print(f"H3 PASS {sum(r['status'] == 'PASS' for r in h3)}/{len(h3)}; FAIL {sum(r['status'] == 'FAIL' for r in h3)}; "
          f"INCONCLUSIVE {sum(r['status'] == 'INCONCLUSIVE' for r in h3)}")
    if discrepancies:
        print(f"DISCREPANCIES: {len(discrepancies)} (see results.json)")
    return 0 if status == "ACCEPTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
