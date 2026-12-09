"""Independent implementation of Mini-Frontier-Lab's documented scoring equations.

This module deliberately does NOT import anything from `minifrontierlab`. It is written from the
published equations only:

    src/minifrontierlab/scoring.py:33-45   (docstring lines 6-14 describe the same rules)
    docs/running.md                        (Frontier rate and Frontier score)

Arithmetic that upstream performs "as written" (scoring.py:28-31) is reproduced with exact
rational arithmetic (`fractions.Fraction`) so the independent result does not inherit float
artifacts from the comparison target.
"""

from __future__ import annotations

from fractions import Fraction

TOLERANCE = 1e-9


def _exact(value: float | int) -> Fraction:
    """The number as written: str(0.1) -> 1/10, not the nearest binary float."""
    return Fraction(str(value))


def add(a: float, b: float) -> float:
    """Sum as written; mirrors upstream scoring.add without importing it."""
    return float(_exact(a) + _exact(b))


def rate_bar(frontier_level: float, sd: float, direction: str) -> float:
    """Frontier rate bar: level minus one SD, plus one SD when lower is better."""
    level, spread = _exact(frontier_level), _exact(sd)
    if direction == "higher":
        return float(level - spread)
    if direction == "lower":
        return float(level + spread)
    raise ValueError(f"unknown direction: {direction!r}")


def at_or_beyond(score: float, bar: float, direction: str) -> bool:
    """Whether a score reaches the bar in the better direction."""
    if direction == "higher":
        return score >= bar
    if direction == "lower":
        return score <= bar
    raise ValueError(f"unknown direction: {direction!r}")


def frontier_score(score: float, start: float, bar: float) -> float:
    """Distance from start to bar, clamped to [0, 1]."""
    if bar == start:
        raise ZeroDivisionError("bar equals start: the score is undefined")
    moved = (_exact(score) - _exact(start)) / (_exact(bar) - _exact(start))
    return float(max(Fraction(0), min(Fraction(1), moved)))


def verdict(
    *,
    score: float | int | None,
    start: float,
    frontier_level: float,
    sd: float,
    direction: str,
    reward: float,
    gates_passed: bool = True,
    score_offset: float = 0.0,
) -> dict:
    """A per-trial verdict, mirroring the documented per-trial rules.

    Missing or non-numeric scores are treated as "graded without a score": nothing reached,
    Frontier score 0.0 (scoring.py:136-139). A failed gate forces Frontier score 0.0
    (scoring.py:133). `reached` additionally requires the grader's reward to be 1.0
    (scoring.py:132).
    """
    bar = rate_bar(frontier_level, sd, direction)

    if not isinstance(score, (int, float)) or isinstance(score, bool):
        return {"score": None, "rate_bar": bar, "reached": False, "frontier_score": 0.0, "note": "no numeric score"}

    adjusted = add(score, score_offset)
    beyond = at_or_beyond(adjusted, bar, direction)
    reached = reward >= 1.0 and beyond
    fscore = frontier_score(adjusted, start, bar) if gates_passed else 0.0
    return {
        "score": adjusted,
        "rate_bar": bar,
        "reached": reached,
        "frontier_score": fscore,
        "note": "beyond the bar, but reward 0" if (beyond and gates_passed and not reached) else "",
    }


def scenario_points(start: float, frontier_level: float, sd: float, direction: str) -> dict[str, float]:
    """The five deterministic points in the synthetic matrix."""
    bar = rate_bar(frontier_level, sd, direction)
    span = abs(bar - start)
    step = span * 0.1 if span else 1.0
    if direction == "higher":
        above = frontier_level + step
        below = start - step
    else:
        above = frontier_level - step
        below = start + step
    return {"baseline": start, "rate_threshold": bar, "frontier_level": frontier_level, "above_frontier": above, "below_baseline": below}
