"""Exact threshold analysis, deterministic permutation sampling, and sensitivity."""

from __future__ import annotations

import hashlib
import math
from typing import Any

from .config import MAX_VALUE, validate_scenario


_SHARE_SCALE = 1_000_000
_SAMPLE_MAX = 100_000
_SAMPLE_WORK_MAX = 5_000_000
_SEED_MAX = 2**63 - 1


def _rounded_share(count: int, denominator: int) -> str:
    scaled, remainder = divmod(count * _SHARE_SCALE, denominator)
    if remainder * 2 >= denominator:
        scaled += 1
    return f"{scaled // _SHARE_SCALE}.{scaled % _SHARE_SCALE:06d}"


def _totals(scenario: dict[str, Any]) -> tuple[int, str, int, int]:
    total = scenario["baseline"] + sum(item["weight"] for item in scenario["items"])
    baseline = scenario["baseline"]
    capacity = scenario["capacity"]
    status = (
        "baseline-overloaded"
        if baseline > capacity
        else "overloaded"
        if total > capacity
        else "safe"
    )
    return total, status, max(0, total - capacity), max(0, capacity - total)


def _observed_trigger(scenario: dict[str, Any], status: str) -> str | None:
    if status == "baseline-overloaded":
        return None
    running = scenario["baseline"]
    for item in scenario["items"]:
        running += item["weight"]
        if running > scenario["capacity"]:
            return item["id"]
    return None


def _subset_tables(items: list[dict[str, Any]]) -> tuple[list[int], list[int]]:
    count = 1 << len(items)
    weights = [0] * count
    costs = [0] * count
    for mask in range(1, count):
        bit = mask & -mask
        index = bit.bit_length() - 1
        previous = mask ^ bit
        weights[mask] = weights[previous] + items[index]["weight"]
        costs[mask] = costs[previous] + items[index]["removal_cost"]
    return weights, costs


def _enumerate_sets(
    scenario: dict[str, Any], subset_weights: list[int], subset_costs: list[int]
) -> tuple[list[list[str]], dict[str, Any]]:
    items = scenario["items"]
    baseline = scenario["baseline"]
    capacity = scenario["capacity"]
    total = baseline + subset_weights[-1]
    ids = [item["id"] for item in items]
    if baseline > capacity:
        return [[]], {
            "status": "infeasible",
            "cost": None,
            "count": None,
            "sets": [],
        }
    if total <= capacity:
        return [], {"status": "feasible", "cost": 0, "count": 0, "sets": [[]]}

    minimal: list[list[str]] = []
    for mask, item_weight in enumerate(subset_weights):
        if mask == 0 or baseline + item_weight <= capacity:
            continue
        if all(
            not mask & (1 << index)
            or baseline + item_weight - items[index]["weight"] <= capacity
            for index in range(len(items))
        ):
            minimal.append(
                sorted(ids[index] for index in range(len(items)) if mask & (1 << index))
            )
    minimal.sort(key=lambda values: (len(values), tuple(values)))

    best_key: tuple[int, int] | None = None
    optimal: list[list[str]] = []
    for mask, removed_weight in enumerate(subset_weights):
        if total - removed_weight > capacity:
            continue
        key = (subset_costs[mask], mask.bit_count())
        chosen = sorted(ids[index] for index in range(len(items)) if mask & (1 << index))
        if best_key is None or key < best_key:
            best_key = key
            optimal = [chosen]
        elif key == best_key:
            optimal.append(chosen)
    optimal.sort(key=lambda values: (len(values), tuple(values)))
    assert best_key is not None
    return minimal, {
        "status": "feasible",
        "cost": best_key[0],
        "count": best_key[1],
        "sets": optimal,
    }


def _exact_counts(scenario: dict[str, Any], subset_weights: list[int]) -> tuple[list[int], int]:
    items = scenario["items"]
    count = len(items)
    denominator = math.factorial(count)
    pivot_counts = [0] * count
    baseline = scenario["baseline"]
    capacity = scenario["capacity"]
    if baseline > capacity or baseline + subset_weights[-1] <= capacity:
        return pivot_counts, denominator

    factorials = [math.factorial(size) for size in range(count + 1)]
    for index, item in enumerate(items):
        bit = 1 << index
        for mask, weight in enumerate(subset_weights):
            if mask & bit:
                continue
            if baseline + weight <= capacity < baseline + weight + item["weight"]:
                size = mask.bit_count()
                pivot_counts[index] += factorials[size] * factorials[count - size - 1]
    return pivot_counts, denominator


def _sample_index(seed: int, sample_index: int, position: int, upper: int) -> int:
    span = upper + 1
    limit = (1 << 256) - ((1 << 256) % span)
    attempt = 0
    while True:
        message = f"last-straw-v1|{seed}|{sample_index}|{position}|{attempt}".encode(
            "ascii"
        )
        draw = int.from_bytes(hashlib.sha256(message).digest(), "big")
        if draw < limit:
            return draw % span
        attempt += 1


def _sample_counts(
    scenario: dict[str, Any], samples: int, seed: int
) -> tuple[list[int], int]:
    items = sorted(scenario["items"], key=lambda item: item["id"])
    counts = [0] * len(items)
    baseline = scenario["baseline"]
    capacity = scenario["capacity"]
    total = baseline + sum(item["weight"] for item in items)
    if baseline <= capacity < total:
        for sample_index in range(samples):
            order = list(range(len(items)))
            for position in range(len(order) - 1, 0, -1):
                chosen = _sample_index(seed, sample_index, position, position)
                order[position], order[chosen] = order[chosen], order[position]
            running = baseline
            for item_index in order:
                running += items[item_index]["weight"]
                if running > capacity:
                    counts[item_index] += 1
                    break
    counts_by_id = {item["id"]: counts[index] for index, item in enumerate(items)}
    return [counts_by_id[item["id"]] for item in scenario["items"]], samples


def analyze(
    scenario: dict[str, Any],
    mode: str = "exact",
    samples: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    """Analyze a model without mutating its input."""
    model = validate_scenario(scenario)
    if mode not in ("exact", "sample"):
        raise ValueError("mode must be 'exact' or 'sample'")
    if mode == "exact":
        if samples is not None or seed is not None:
            raise ValueError("samples and seed are only valid in sample mode")
        if len(model["items"]) > 16:
            raise ValueError("exact mode supports at most 16 items; use --mode sample")
    else:
        if len(model["items"]) > 100:
            raise ValueError("sample mode supports at most 100 items")
        samples = 5000 if samples is None else samples
        seed = 7 if seed is None else seed
        if type(samples) is not int or not 1 <= samples <= _SAMPLE_MAX:
            raise ValueError(f"samples must be an integer from 1 to {_SAMPLE_MAX}")
        if type(seed) is not int or not 0 <= seed <= _SEED_MAX:
            raise ValueError(f"seed must be an integer from 0 to {_SEED_MAX}")
        if len(model["items"]) * samples > _SAMPLE_WORK_MAX:
            raise ValueError(
                f"sample workload exceeds {_SAMPLE_WORK_MAX} item-samples"
            )

    total, status, excess, headroom = _totals(model)
    observed_trigger = _observed_trigger(model, status)
    if mode == "exact":
        subset_weights, subset_costs = _subset_tables(model["items"])
        minimal_sets, minimum_removal = _enumerate_sets(
            model, subset_weights, subset_costs
        )
        counts, denominator = _exact_counts(model, subset_weights)
        sample_seed = None
        minimal_report: list[list[str]] | None = minimal_sets
    else:
        counts, denominator = _sample_counts(model, samples, seed)
        sample_seed = seed
        minimum_removal = {
            "status": "not-computed",
            "cost": None,
            "count": None,
            "sets": None,
        }
        minimal_report = None

    pivotal = []
    for index, item in enumerate(model["items"]):
        pivotal.append(
            {
                "id": item["id"],
                "label": item["label"],
                "weight": item["weight"],
                "removal_cost": item["removal_cost"],
                "count": counts[index],
                "share": _rounded_share(counts[index], denominator),
            }
        )
    pivotal.sort(key=lambda row: (-row["count"], row["id"]))
    return {
        "schema_version": 1,
        "scenario": model["id"],
        "title": model["title"],
        "mode": mode,
        "baseline": model["baseline"],
        "capacity": model["capacity"],
        "total": total,
        "excess": excess,
        "headroom": headroom,
        "status": status,
        "observed_trigger": observed_trigger,
        "pivotal_denominator": denominator,
        "sample_seed": sample_seed,
        "pivotal": pivotal,
        "minimal_overload_sets": minimal_report,
        "minimum_removal": minimum_removal,
    }


def analyze_sensitivity(
    scenario: dict[str, Any], capacities: list[int] | tuple[int, ...]
) -> dict[str, Any]:
    """Return exact analyses for a small, sorted set of capacities."""
    model = validate_scenario(scenario)
    if len(model["items"]) > 16:
        raise ValueError("sensitivity supports at most 16 items")
    if not isinstance(capacities, (list, tuple)):
        raise ValueError("capacities must be a list or tuple")
    if not 1 <= len(capacities) <= 10:
        raise ValueError("capacities must contain 1..10 values")
    checked: list[int] = []
    for value in capacities:
        if type(value) is not int or not 0 <= value <= MAX_VALUE:
            raise ValueError(f"capacity must be an integer from 0 to {MAX_VALUE}")
        checked.append(value)
    if len(set(checked)) != len(checked):
        raise ValueError("capacities must be unique")

    results = []
    for capacity in sorted(checked):
        revised = dict(model)
        revised["capacity"] = capacity
        report = analyze(revised)
        results.append(
            {
                "capacity": capacity,
                "total": report["total"],
                "excess": report["excess"],
                "headroom": report["headroom"],
                "status": report["status"],
                "observed_trigger": report["observed_trigger"],
                "minimal_overload_count": len(report["minimal_overload_sets"]),
                "minimum_removal_cost": report["minimum_removal"]["cost"],
                "pivotal": [
                    {
                        "id": row["id"],
                        "count": row["count"],
                        "denominator": report["pivotal_denominator"],
                        "share": row["share"],
                    }
                    for row in report["pivotal"]
                ],
            }
        )
    return {
        "schema_version": 1,
        "scenario": model["id"],
        "title": model["title"],
        "mode": "sensitivity",
        "results": results,
    }
