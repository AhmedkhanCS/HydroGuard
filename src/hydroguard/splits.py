"""Scenario-grouped dataset splits and input quality checks."""

from collections import defaultdict
import random
from typing import Iterable, Mapping


DEFAULT_RATIOS = {"train": 0.70, "validation": 0.15, "test": 0.15}


def split_by_scenario(
    rows: Iterable[Mapping],
    *,
    scenario_key: str = "scenario_id",
    ratios: Mapping[str, float] = DEFAULT_RATIOS,
    seed: int = 42,
    min_scenarios: int = 3,
):
    """Split rows by scenario so readings from one scenario cannot leak.

    Returns split row lists, scenario assignments, and summary counts. At least
    ``min_scenarios`` distinct, non-empty scenario identifiers are required.
    """
    if not scenario_key:
        raise ValueError("scenario_key must not be empty")
    if min_scenarios < 1:
        raise ValueError("min_scenarios must be at least one")
    if not ratios or any(not isinstance(name, str) or not name for name in ratios):
        raise ValueError("split names must be non-empty strings")
    if any(not isinstance(weight, (int, float)) or weight <= 0 for weight in ratios.values()):
        raise ValueError("split ratios must be positive numbers")
    total_ratio = sum(ratios.values())
    if abs(total_ratio - 1.0) > 1e-9:
        raise ValueError("split ratios must sum to 1")

    groups = defaultdict(list)
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, Mapping):
            raise ValueError(f"row {index} must be a mapping")
        scenario = row.get(scenario_key)
        if scenario is None or not str(scenario).strip():
            raise ValueError(f"row {index} is missing {scenario_key}")
        groups[str(scenario)].append(row)

    if len(groups) < min_scenarios:
        raise ValueError(
            f"quality gate failed: found {len(groups)} scenarios; "
            f"need at least {min_scenarios}"
        )

    names = list(ratios)
    shuffled = sorted(groups)
    random.Random(seed).shuffle(shuffled)
    # Give every split at least one scenario, then allocate remaining groups
    # to the split with the largest proportional shortfall.
    if len(shuffled) < len(names):
        raise ValueError(f"quality gate failed: need at least {len(names)} scenarios for all splits")
    assigned = {name: [] for name in names}
    for name, scenario in zip(names, shuffled[:len(names)]):
        assigned[name].append(scenario)
    for scenario in shuffled[len(names):]:
        name = max(
            names,
            key=lambda candidate: ratios[candidate] * len(shuffled) - len(assigned[candidate]),
        )
        assigned[name].append(scenario)

    result = {
        name: [row for scenario in scenario_ids for row in groups[scenario]]
        for name, scenario_ids in assigned.items()
    }
    return {
        "splits": result,
        "scenario_ids": assigned,
        "scenario_count": len(groups),
        "row_count": sum(map(len, groups.values())),
        "status": "ready",
    }


def run(rows=(), **kwargs):
    """Run the split and data-quality gate."""
    return split_by_scenario(rows, **kwargs)
