"""Automated tests for Experiment 001.

Run from the repository root:
    python3 -m pytest experiments/001-frontier-verification/tests -q
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP))

import independent_scorer as ind  # noqa: E402


def test_rate_bar_higher_and_lower():
    assert ind.rate_bar(0.7149, 0.011, "higher") == pytest.approx(0.7039, abs=1e-12)
    assert ind.rate_bar(2.3100, 0.0011, "lower") == pytest.approx(2.3111, abs=1e-12)
    assert ind.rate_bar(197132314, 0, "lower") == pytest.approx(197132314.0, abs=1e-6)


def test_at_or_beyond_direction():
    assert ind.at_or_beyond(0.7039, 0.7039, "higher")
    assert not ind.at_or_beyond(0.7038, 0.7039, "higher")
    assert ind.at_or_beyond(2.3111, 2.3111, "lower")
    assert not ind.at_or_beyond(2.3112, 2.3111, "lower")


def test_frontier_score_clamps():
    assert ind.frontier_score(2.5364, 2.5364, 2.31) == pytest.approx(0.0)
    assert ind.frontier_score(2.31, 2.5364, 2.31) == pytest.approx(1.0)
    # lower is better: 3.0 is worse than the 2.5364 start -> clamped to 0
    assert ind.frontier_score(3.0, 2.5364, 2.31) == pytest.approx(0.0)
    # lower is better: 2.0 is better than the 2.31 bar -> clamped to 1
    assert ind.frontier_score(2.0, 2.5364, 2.31) == pytest.approx(1.0)
    mid = ind.frontier_score((2.5364 + 2.31) / 2, 2.5364, 2.31)
    assert mid == pytest.approx(0.5, abs=1e-9)


def test_verdict_gate_and_missing():
    common = dict(start=2.5364, frontier_level=2.31, sd=0.0011, direction="lower", reward=1.0)
    ok = ind.verdict(score=2.31, **common)
    assert ok["reached"] is True
    assert ok["frontier_score"] == pytest.approx(1.0)

    gated = ind.verdict(score=2.31, gates_passed=False, **common)
    assert gated["frontier_score"] == 0.0

    missing = ind.verdict(score=None, **common)
    assert missing["reached"] is False and missing["frontier_score"] == 0.0

    invalid = ind.verdict(score="nope", **common)
    assert invalid["reached"] is False and invalid["frontier_score"] == 0.0


def test_score_offset_is_applied():
    # mfl02 holds a raw throughput that counts the context length; the bars are offset from it.
    common = dict(start=0.0, frontier_level=5007.0, sd=52.0, direction="higher", reward=1.0)
    raw = 5007.0 + 1048576.0  # adjusted -> 5007 after the -1048576 offset
    v = ind.verdict(score=raw, score_offset=-1048576.0, **common)
    assert v["score"] == pytest.approx(5007.0)
    assert v["frontier_score"] == pytest.approx(1.0)


def test_scenario_points_are_on_the_correct_side():
    higher = ind.scenario_points(0.0, 1.0, 0.1, "higher")
    assert higher["baseline"] == 0.0
    assert higher["rate_threshold"] == pytest.approx(0.9)
    assert higher["above_frontier"] > 1.0
    assert higher["below_baseline"] < 0.0

    lower = ind.scenario_points(2.0, 1.0, 0.1, "lower")
    assert lower["rate_threshold"] == pytest.approx(1.1)
    assert lower["above_frontier"] < 1.0
    assert lower["below_baseline"] > 2.0


def _load_upstream():
    upstream = Path("/workspaces/Mini-Frontier-Lab")
    scoring_path = upstream / "src" / "minifrontierlab" / "scoring.py"
    if not scoring_path.is_file():
        pytest.skip("upstream checkout not available")
    sys.path.insert(0, str(upstream / "src"))
    import minifrontierlab.scoring as scoring  # noqa

    return scoring


def test_independent_matches_upstream_rate_bar_and_score():
    scoring = _load_upstream()
    for level, sd, direction in [
        (0.7149, 0.011, "higher"),
        (2.31, 0.0011, "lower"),
        (197132314, 0, "lower"),
        (1.299, 0.013, "higher"),
    ]:
        table = {"frontier_level": level, "sd": sd}
        assert ind.rate_bar(level, sd, direction) == pytest.approx(
            scoring.rate_bar(table, direction), abs=1e-12
        )
        bar = ind.rate_bar(level, sd, direction)
        start = level - 0.5 if direction == "higher" else level + 0.5
        for score in (start, bar, level, start + 0.25, start - 0.25):
            assert ind.frontier_score(score, start, bar) == pytest.approx(
                scoring.frontier_score(score, start, bar), abs=1e-9
            )


def test_independent_matches_upstream_trial_verdict(tmp_path):
    scoring = _load_upstream()
    # Reuse the experiment's synthetic-trial builder.
    spec = importlib.util.spec_from_file_location("run_experiment", EXP / "run_experiment.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    trial = mod.make_trial(
        tmp_path, "mfl15-pretrain-speedrun-12h", "H100",
        score=2.31, reward=1.0, gates=True, score_key="score",
    )
    row = scoring.read_trial(trial)
    v = ind.verdict(
        score=2.31, start=2.5364, frontier_level=2.31, sd=0.0011,
        direction="lower", reward=1.0, gates_passed=True,
    )
    assert row["reached"] == v["reached"]
    assert row["frontier_score"] == pytest.approx(v["frontier_score"], abs=1e-9)
