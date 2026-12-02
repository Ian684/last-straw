from __future__ import annotations

import copy
import csv
import hashlib
import html.parser
import io
import itertools
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from last_straw.config import MAX_VALUE, load_scenario, validate_scenario
from last_straw.engine import analyze, analyze_sensitivity
from last_straw.reports import (
    DISCLAIMER,
    SAMPLE_NOTE,
    render_csv,
    render_html,
    render_json,
    render_text,
)


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
HASHES = {
    "docs/SPEC.md": "ad43a527fe26c3180a4d1cdce21afea16a64f7a70780bc52480d11a1ffaa0137",
    "docs/ACCEPTANCE.md": "7428bdaee69d0daad40e31be5556290163a0ae173da8a14b21c2d98c4ead0f37",
    "examples/server.json": "5515272f7f54ae946af42a91180259805e6654601ddd3f65ce075e843acbe0ed",
    "examples/time.json": "ac324889bf5416fc5dc37a4a5b842ddb499119d1468df49f83e1c22685d3e75f",
    "examples/budget.json": "7b8d5a0e673966c5a65ef06489b92ccb97970575919490d8601b08dc0946f1e0",
    "examples/control.json": "cc608bbad54f0b1f02d930e2343cbc4b365ab9de8bb819e6b7f4e31e229073bb",
    "examples/expected.json": "05441307b307bbd08544b2c61c873b7ec28b72bc4d3f979362bb3b80f90f8fcf",
    "examples/expected.csv": "235a54d4e3a3f36edd718c22d0069628e9cf5efc5c5a80e009e6f7f38f6a3e9a",
}


def item(identifier: str, weight: int, cost: int = 1, label: str | None = None):
    return {
        "id": identifier,
        "label": identifier if label is None else label,
        "weight": weight,
        "removal_cost": cost,
    }


def model(
    items=None,
    baseline: int = 0,
    capacity: int = 10,
    identifier: str = "test",
    title: str = "Test scenario",
):
    return {
        "schema_version": 1,
        "id": identifier,
        "title": title,
        "baseline": baseline,
        "capacity": capacity,
        "items": list(items or []),
    }


def permutation_oracle(scenario):
    values = scenario["items"]
    denominator = math.factorial(len(values))
    counts = {entry["id"]: 0 for entry in values}
    total = scenario["baseline"] + sum(entry["weight"] for entry in values)
    if scenario["baseline"] <= scenario["capacity"] < total:
        for ordering in itertools.permutations(values):
            running = scenario["baseline"]
            for entry in ordering:
                running += entry["weight"]
                if running > scenario["capacity"]:
                    counts[entry["id"]] += 1
                    break
    return counts, denominator


def subset_oracle(scenario):
    values = scenario["items"]
    count = len(values)
    base = scenario["baseline"]
    capacity = scenario["capacity"]
    total = base + sum(entry["weight"] for entry in values)
    if base > capacity:
        minimal = [[]]
        removal = {"status": "infeasible", "cost": None, "count": None, "sets": []}
    else:
        minimal = []
        for mask in range(1 << count):
            coalition = [values[i] for i in range(count) if mask & (1 << i)]
            coalition_weight = base + sum(entry["weight"] for entry in coalition)
            if coalition_weight > capacity and all(
                coalition_weight - entry["weight"] <= capacity for entry in coalition
            ):
                minimal.append(sorted(entry["id"] for entry in coalition))
        minimal.sort(key=lambda result: (len(result), tuple(result)))
        candidates = []
        for mask in range(1 << count):
            removed = [values[i] for i in range(count) if mask & (1 << i)]
            remaining = total - sum(entry["weight"] for entry in removed)
            if remaining <= capacity:
                key = (sum(entry["removal_cost"] for entry in removed), len(removed))
                candidates.append((key, sorted(entry["id"] for entry in removed)))
        best = min(key for key, _ in candidates)
        plans = sorted(
            (ids for key, ids in candidates if key == best),
            key=lambda result: (len(result), tuple(result)),
        )
        removal = {
            "status": "feasible",
            "cost": best[0],
            "count": best[1],
            "sets": plans,
        }
    return minimal, removal


def sample_oracle(scenario, samples, seed):
    entries = sorted(scenario["items"], key=lambda entry: entry["id"])
    counts = {entry["id"]: 0 for entry in entries}
    base = scenario["baseline"]
    total = base + sum(entry["weight"] for entry in entries)
    if base <= scenario["capacity"] < total:
        for sample_index in range(samples):
            order = list(range(len(entries)))
            for j in range(len(order) - 1, 0, -1):
                span = j + 1
                ceiling = (1 << 256) - ((1 << 256) % span)
                attempt = 0
                while True:
                    payload = (
                        f"last-straw-v1|{seed}|{sample_index}|{j}|{attempt}"
                    ).encode("ascii")
                    digest = int.from_bytes(hashlib.sha256(payload).digest(), "big")
                    if digest < ceiling:
                        selected = digest % span
                        break
                    attempt += 1
                order[j], order[selected] = order[selected], order[j]
            remaining = base
            for index in order:
                remaining += entries[index]["weight"]
                if remaining > scenario["capacity"]:
                    counts[entries[index]["id"]] += 1
                    break
    return counts


def run_cli(*arguments, cwd=ROOT):
    environment = os.environ.copy()
    existing = environment.get("PYTHONPATH")
    environment["PYTHONPATH"] = str(ROOT) + (
        os.pathsep + existing if existing else ""
    )
    return subprocess.run(
        [sys.executable, "-m", "last_straw", *map(str, arguments)],
        cwd=cwd,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )


class ValidationAcceptance(unittest.TestCase):
    def test_A001_loads_all_bundles_and_server_model(self):
        models = [load_scenario(name) for name in ("budget", "control", "server", "time")]
        self.assertEqual({entry["id"] for entry in models}, {"budget", "control", "server", "time"})
        self.assertEqual(len(models), len({entry["id"] for entry in models}))
        self.assertEqual(analyze(load_scenario("server"))["scenario"], "server")

    def test_A002_utf8_bom_and_traditional_chinese_round_trip(self):
        scenario = model([item("task", 1, label="資料處理")], title="容量測試")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scenario.json"
            path.write_bytes(b"\xef\xbb\xbf" + json.dumps(scenario, ensure_ascii=False).encode())
            loaded = load_scenario(path)
        self.assertEqual(loaded["title"], "容量測試")
        self.assertEqual(loaded["items"][0]["label"], "資料處理")

    def test_A003_rejects_malformed_encoding_and_deep_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            for payload in (b"{", b"\xff"):
                path.write_bytes(payload)
                with self.subTest(payload=payload), self.assertRaises(ValueError):
                    load_scenario(path)
            path.write_text("[" * 80 + "0" + "]" * 80, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_scenario(path)

    def test_A004_rejects_duplicate_keys_at_every_depth(self):
        duplicate_top = '{"schema_version":1,"schema_version":1}'
        duplicate_nested = (
            '{"schema_version":1,"id":"x","title":"x","baseline":0,'
            '"capacity":0,"items":[{"id":"a","id":"b","label":"x",'
            '"weight":0,"removal_cost":0}]}'
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.json"
            for text in (duplicate_top, duplicate_nested):
                path.write_text(text, encoding="utf-8")
                with self.subTest(text=text), self.assertRaises(ValueError):
                    load_scenario(path)

    def test_A005_rejects_nonfinite_json_constants(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "number.json"
            for value in ("NaN", "Infinity", "-Infinity"):
                path.write_text(
                    '{"schema_version":1,"id":"x","title":"x","baseline":'
                    + value
                    + ',"capacity":0,"items":[]}',
                    encoding="utf-8",
                )
                with self.subTest(value=value), self.assertRaises(ValueError):
                    load_scenario(path)

    def test_A006_requires_exact_top_level_and_item_keys(self):
        valid = model([item("a", 1)])
        cases = []
        cases.append({key: value for key, value in valid.items() if key != "capacity"})
        cases.append({**valid, "extra": 1})
        missing_item = copy.deepcopy(valid)
        del missing_item["items"][0]["weight"]
        cases.append(missing_item)
        unknown_item = copy.deepcopy(valid)
        unknown_item["items"][0]["extra"] = 1
        cases.append(unknown_item)
        for candidate in cases:
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                validate_scenario(candidate)

    def test_A007_rejects_bool_float_string_and_null_integer_fields(self):
        base = model([item("a", 1)])
        fields = (
            ("schema_version", None),
            ("baseline", None),
            ("capacity", None),
            ("items", "weight", None),
            ("items", "removal_cost", None),
        )
        for field in fields:
            for bad in (True, 1.0, "1", None):
                candidate = copy.deepcopy(base)
                if field[0] == "items":
                    candidate["items"][0][field[1]] = bad
                    name = f"items.{field[1]}"
                else:
                    candidate[field[0]] = bad
                    name = field[0]
                with self.subTest(field=name, value=bad), self.assertRaises(ValueError):
                    validate_scenario(candidate)

    def test_A008_rejects_invalid_schema_version(self):
        for value in (0, 2, True, 1.0):
            candidate = model()
            candidate["schema_version"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_scenario(candidate)

    def test_A009_rejects_invalid_overlong_unicode_and_uppercase_ids(self):
        for identifier in ("A", "1abc", "é", "a" * 41, "with space", "a_"):
            candidate = model()
            candidate["id"] = identifier
            with self.subTest(identifier=identifier), self.assertRaises(ValueError):
                validate_scenario(candidate)
        for identifier in ("A", "é", "a" * 41):
            with self.subTest(item_id=identifier), self.assertRaises(ValueError):
                validate_scenario(model([item(identifier, 0)]))

    def test_A010_rejects_blank_overlong_control_and_surrogate_labels(self):
        for label in ("", " \t ", "x" * 161, "line\nbreak", "del\x7f", "\ud800"):
            candidate = model(title=label)
            with self.subTest(label=repr(label)), self.assertRaises(ValueError):
                validate_scenario(candidate)
        for label in (" ", "x" * 161, "tab\t", "\udfff"):
            with self.subTest(item_label=repr(label)), self.assertRaises(ValueError):
                validate_scenario(model([item("a", 1, label=label)]))

    def test_A011_rejects_duplicate_item_ids(self):
        with self.assertRaisesRegex(ValueError, "duplicate item id"):
            validate_scenario(model([item("same", 1), item("same", 2)]))

    def test_A012_checks_numeric_bounds_and_accepts_endpoints(self):
        baseline = model([item("a", 0, 0)], baseline=0, capacity=MAX_VALUE)
        validate_scenario(baseline)
        for field in ("baseline", "capacity"):
            for bad in (-1, MAX_VALUE + 1):
                candidate = model()
                candidate[field] = bad
                with self.subTest(field=field, value=bad), self.assertRaises(ValueError):
                    validate_scenario(candidate)
        for field in ("weight", "removal_cost"):
            for bad in (-1, MAX_VALUE + 1):
                candidate = model([item("a", 0, 0)])
                candidate["items"][0][field] = bad
                with self.subTest(field=field, value=bad), self.assertRaises(ValueError):
                    validate_scenario(candidate)
        self.assertEqual(
            validate_scenario(
                model([item("a", MAX_VALUE, MAX_VALUE)], baseline=MAX_VALUE, capacity=MAX_VALUE)
            )["items"][0]["removal_cost"],
            MAX_VALUE,
        )

    def test_A013_accepts_zero_and_one_hundred_items_but_not_one_hundred_one(self):
        self.assertEqual(validate_scenario(model())["items"], [])
        hundred = [item(f"i{index}", 0) for index in range(100)]
        self.assertEqual(len(validate_scenario(model(hundred))["items"]), 100)
        with self.assertRaises(ValueError):
            validate_scenario(model(hundred + [item("extra", 0)]))

    def test_A014_rejects_oversize_directory_missing_and_nonregular_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            oversized = root / "oversized.json"
            oversized.write_bytes(b" " * (256 * 1024 + 1))
            with self.assertRaises(ValueError):
                load_scenario(oversized)
            with self.assertRaises(ValueError):
                load_scenario(root)
            with self.assertRaises(FileNotFoundError):
                load_scenario(root / "missing.json")
            if hasattr(os, "mkfifo"):
                fifo = root / "pipe"
                os.mkfifo(fifo)
                with self.assertRaises(ValueError):
                    load_scenario(fifo)

    def test_A015_validation_returns_a_defensive_copy(self):
        source = model([item("a", 2)])
        checked = validate_scenario(source)
        checked["items"][0]["label"] = "changed"
        checked["items"].append(item("b", 3))
        self.assertEqual(source["items"], [item("a", 2)])


class ExactAcceptance(unittest.TestCase):
    def test_A016_server_report_matches_complete_golden_json_and_key_order(self):
        expected = json.loads((EXAMPLES / "expected.json").read_text(encoding="utf-8"))
        actual = analyze(load_scenario("server"))
        self.assertEqual(actual, expected)
        self.assertEqual(list(actual), list(expected))
        self.assertEqual(render_json(actual), (EXAMPLES / "expected.json").read_text(encoding="utf-8"))

    def test_A017_server_csv_matches_golden_bytes(self):
        self.assertEqual(
            render_csv(analyze(load_scenario("server"))).encode("utf-8"),
            (EXAMPLES / "expected.csv").read_bytes(),
        )

    def test_A018_totals_excess_headroom_and_strict_equality(self):
        report = analyze(load_scenario("server"))
        self.assertEqual(
            (report["total"], report["excess"], report["headroom"], report["status"]),
            (121, 21, 0, "overloaded"),
        )
        equal = analyze(load_scenario("control"))
        self.assertEqual((equal["total"], equal["excess"], equal["headroom"]), (10, 0, 0))
        self.assertEqual(equal["status"], "safe")

    def test_A019_input_order_changes_trigger_only(self):
        original = load_scenario("server")
        reordered = copy.deepcopy(original)
        reordered["items"] = [reordered["items"][1], reordered["items"][0], *reordered["items"][2:]]
        first = analyze(original)
        second = analyze(reordered)
        self.assertEqual(first["observed_trigger"], "b")
        self.assertEqual(second["observed_trigger"], "a")
        self.assertEqual(
            {row["id"]: row["count"] for row in first["pivotal"]},
            {row["id"]: row["count"] for row in second["pivotal"]},
        )
        self.assertEqual(first["minimal_overload_sets"], second["minimal_overload_sets"])

    def test_A020_capacity_equal_to_total_is_safe(self):
        report = analyze(load_scenario("control"))
        self.assertEqual(report["status"], "safe")
        self.assertTrue(all(row["count"] == 0 for row in report["pivotal"]))
        self.assertEqual(report["minimal_overload_sets"], [])

    def test_A021_baseline_overload_has_empty_coalition_and_infeasible_removal(self):
        report = analyze(model([item("x", 4)], baseline=11, capacity=10))
        self.assertEqual(report["status"], "baseline-overloaded")
        self.assertEqual(report["minimal_overload_sets"], [[]])
        self.assertEqual(
            report["minimum_removal"],
            {"status": "infeasible", "cost": None, "count": None, "sets": []},
        )
        self.assertTrue(all(row["count"] == 0 for row in report["pivotal"]))

    def test_A022_empty_safe_model_has_unit_denominator(self):
        report = analyze(model())
        self.assertEqual(report["pivotal_denominator"], 1)
        self.assertEqual(report["pivotal"], [])
        self.assertEqual(report["minimal_overload_sets"], [])

    def test_A023_empty_baseline_overloaded_model_has_no_trigger(self):
        report = analyze(model(baseline=1, capacity=0))
        self.assertEqual(report["pivotal_denominator"], 1)
        self.assertIsNone(report["observed_trigger"])
        self.assertEqual(report["minimal_overload_sets"], [[]])

    def test_A024_single_item_equality_is_safe_and_strict_excess_is_pivotal(self):
        safe = analyze(model([item("a", 5)], capacity=5))
        overloaded = analyze(model([item("a", 6)], capacity=5))
        self.assertEqual(safe["status"], "safe")
        self.assertEqual(safe["pivotal"][0]["count"], 0)
        self.assertEqual(overloaded["pivotal"][0]["count"], 1)

    def test_A025_zero_weights_never_pivotal_or_in_nonempty_minimal_sets(self):
        report = analyze(model([item("a", 6), item("zero", 0)], capacity=5))
        self.assertEqual({row["id"]: row["count"] for row in report["pivotal"]}["zero"], 0)
        self.assertEqual(report["minimal_overload_sets"], [["a"]])

    def test_A026_zero_cost_removals_use_cardinality_as_tiebreaker(self):
        report = analyze(
            model(
                [
                    item("a", 5, 0),
                    item("b", 5, 0),
                    item("c", 3, 0),
                    item("d", 2, 0),
                ],
                capacity=10,
            )
        )
        self.assertEqual(report["minimum_removal"]["cost"], 0)
        self.assertEqual(report["minimum_removal"]["count"], 1)
        self.assertEqual(report["minimum_removal"]["sets"], [["a"], ["b"]])

    def test_A027_returns_all_cost_and_cardinality_tied_removals(self):
        report = analyze(model([item("a", 3), item("b", 3), item("c", 2)], capacity=5))
        self.assertEqual(report["minimum_removal"]["cost"], 1)
        self.assertEqual(report["minimum_removal"]["count"], 1)
        self.assertEqual(report["minimum_removal"]["sets"], [["a"], ["b"]])

    def test_A028_cheapest_removal_need_not_be_largest_weight(self):
        report = analyze(
            model(
                [item("big", 10, 100), item("left", 6, 5), item("right", 5, 5)],
                capacity=10,
            )
        )
        self.assertEqual(report["minimum_removal"]["cost"], 10)
        self.assertEqual(report["minimum_removal"]["sets"], [["left", "right"]])

    def test_A029_server_minimal_overload_sets_are_exact(self):
        self.assertEqual(
            analyze(load_scenario("server"))["minimal_overload_sets"],
            [["a", "b"], ["a", "c"], ["b", "c", "d"]],
        )

    def test_A030_every_minimal_set_becomes_safe_when_any_member_is_removed(self):
        scenario = load_scenario("server")
        report = analyze(scenario)
        weights = {entry["id"]: entry["weight"] for entry in scenario["items"]}
        for coalition in report["minimal_overload_sets"]:
            coalition_weight = scenario["baseline"] + sum(weights[key] for key in coalition)
            self.assertGreater(coalition_weight, scenario["capacity"])
            for key in coalition:
                self.assertLessEqual(
                    coalition_weight - weights[key], scenario["capacity"]
                )

    def test_A031_nonminimal_overload_supersets_are_excluded(self):
        report = analyze(model([item("a", 4), item("b", 4), item("c", 1)], capacity=5))
        self.assertEqual(report["minimal_overload_sets"], [["a", "b"]])

    def test_A032_symmetric_items_have_equal_counts_and_alphabetical_ranking(self):
        report = analyze(
            model([item("z", 1), item("b", 1), item("a", 1)], capacity=2)
        )
        self.assertEqual([row["id"] for row in report["pivotal"]], ["a", "b", "z"])
        self.assertEqual([row["count"] for row in report["pivotal"]], [2, 2, 2])

    def test_A033_asymmetric_pivotal_counts_match_brute_permutations(self):
        scenario = model([item("a", 1), item("b", 2), item("c", 3)], capacity=3)
        expected, _ = permutation_oracle(scenario)
        report = analyze(scenario)
        self.assertEqual({row["id"]: row["count"] for row in report["pivotal"]}, expected)
        self.assertGreater(len(set(expected.values())), 1)

    def test_A034_count_accounting_matches_reachable_overload(self):
        for scenario in (
            model([item("a", 2)], capacity=2),
            model([item("a", 2)], baseline=4, capacity=3),
            model([item("a", 2), item("b", 3)], capacity=4),
        ):
            report = analyze(scenario)
            count_sum = sum(row["count"] for row in report["pivotal"])
            reachable = scenario["baseline"] <= scenario["capacity"] < report["total"]
            self.assertEqual(count_sum, report["pivotal_denominator"] if reachable else 0)

    def test_A035_exact_share_uses_half_up_six_place_format_and_zero(self):
        from last_straw.engine import _rounded_share

        self.assertEqual(_rounded_share(1, 2_000_000), "0.000001")
        self.assertEqual(_rounded_share(0, 24), "0.000000")
        self.assertEqual(_rounded_share(1, 3), "0.333333")

    def test_A036_sets_and_rows_follow_canonical_order(self):
        report = analyze(
            model(
                [item("d", 3), item("b", 4), item("c", 4), item("a", 3)],
                capacity=6,
            )
        )
        sets = report["minimal_overload_sets"]
        self.assertEqual(sets, sorted(sets, key=lambda values: (len(values), tuple(values))))
        rows = report["pivotal"]
        self.assertEqual(rows, sorted(rows, key=lambda row: (-row["count"], row["id"])))

    def test_A037_160_seeded_cases_match_independent_permutation_oracle(self):
        rng = random.Random(684001)
        for case in range(160):
            count = rng.randrange(0, 8)
            items = [
                item(f"item-{index}", rng.randrange(0, 9), rng.randrange(0, 7))
                for index in range(count)
            ]
            if case % 4 == 0 and items:
                items[0]["weight"] = 0
            baseline = rng.randrange(0, 12)
            total = baseline + sum(entry["weight"] for entry in items)
            if case % 4 == 1:
                baseline = max(1, baseline)
                capacity = baseline - 1
            elif case % 4 == 0:
                capacity = total
            else:
                capacity = rng.choice(
                    [baseline, total, max(0, total - 1), rng.randrange(0, total + 3)]
                )
            scenario = model(items, baseline=baseline, capacity=capacity)
            expected, denominator = permutation_oracle(scenario)
            actual = analyze(scenario)
            with self.subTest(case=case):
                self.assertEqual(actual["pivotal_denominator"], denominator)
                self.assertEqual(
                    {row["id"]: row["count"] for row in actual["pivotal"]}, expected
                )

    def test_A038_160_seeded_cases_match_independent_subset_and_removal_oracle(self):
        rng = random.Random(684002)
        for case in range(160):
            count = rng.randrange(0, 8)
            items = [
                item(f"item-{index}", rng.randrange(0, 9), rng.randrange(0, 7))
                for index in range(count)
            ]
            if case % 4 == 0 and items:
                items[0]["weight"] = 0
            baseline = rng.randrange(0, 12)
            total = baseline + sum(entry["weight"] for entry in items)
            if case % 4 == 1:
                baseline = max(1, baseline)
                capacity = baseline - 1
            elif case % 4 == 0:
                capacity = total
            else:
                capacity = rng.choice(
                    [baseline, total, max(0, total - 1), rng.randrange(0, total + 3)]
                )
            scenario = model(items, baseline=baseline, capacity=capacity)
            expected_sets, expected_removal = subset_oracle(scenario)
            actual = analyze(scenario)
            with self.subTest(case=case):
                self.assertEqual(actual["minimal_overload_sets"], expected_sets)
                self.assertEqual(actual["minimum_removal"], expected_removal)

    def test_A039_exact_analysis_handles_sixteen_items(self):
        scenario = model(
            [item(f"i{index:02}", 1) for index in range(16)], capacity=15
        )
        report = analyze(scenario)
        self.assertEqual(report["pivotal_denominator"], math.factorial(16))
        self.assertTrue(
            all(row["count"] == math.factorial(15) for row in report["pivotal"])
        )
        self.assertEqual(report["minimal_overload_sets"], [[f"i{index:02}" for index in range(16)]])
        self.assertEqual(sum(row["count"] for row in report["pivotal"]), math.factorial(16))

    def test_A040_exact_mode_rejects_seventeen_items_with_sample_hint(self):
        scenario = model([item(f"i{index:02}", 0) for index in range(17)])
        with self.assertRaisesRegex(ValueError, "--mode sample"):
            analyze(scenario)

    def test_A041_large_integer_values_keep_exact_threshold_semantics(self):
        report = analyze(
            model([item("extra", 1)], baseline=MAX_VALUE, capacity=MAX_VALUE)
        )
        self.assertEqual(report["total"], MAX_VALUE + 1)
        self.assertEqual(report["excess"], 1)
        self.assertEqual(report["pivotal"][0]["count"], 1)

    def test_A042_exact_mode_rejects_sample_and_seed_arguments(self):
        scenario = model([item("a", 1)])
        for arguments in ({"samples": 1}, {"seed": 1}):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                analyze(scenario, **arguments)

    def test_A043_analysis_does_not_mutate_model_or_prior_reports(self):
        scenario = load_scenario("server")
        original = copy.deepcopy(scenario)
        first = analyze(scenario)
        snapshot = copy.deepcopy(first)
        second = analyze(scenario, mode="sample", samples=2, seed=3)
        second["pivotal"].clear()
        self.assertEqual(scenario, original)
        self.assertEqual(first, snapshot)


class SampleAcceptance(unittest.TestCase):
    def test_A044_fixed_seed_and_sample_count_are_reproducible(self):
        scenario = load_scenario("server")
        self.assertEqual(
            analyze(scenario, mode="sample", samples=30, seed=123),
            analyze(scenario, mode="sample", samples=30, seed=123),
        )

    def test_A045_sample_pivots_match_independent_sha256_shuffle_oracle(self):
        scenario = load_scenario("server")
        expected = sample_oracle(scenario, samples=17, seed=91)
        report = analyze(scenario, mode="sample", samples=17, seed=91)
        self.assertEqual({row["id"]: row["count"] for row in report["pivotal"]}, expected)

    def test_A046_server_twenty_thousand_samples_are_within_tolerance(self):
        exact = analyze(load_scenario("server"))
        sampled = analyze(load_scenario("server"), mode="sample", samples=20_000, seed=7)
        exact_shares = {row["id"]: float(row["share"]) for row in exact["pivotal"]}
        for row in sampled["pivotal"]:
            self.assertLessEqual(abs(float(row["share"]) - exact_shares[row["id"]]), 0.03)

    def test_A047_reachable_sample_counts_sum_to_sample_denominator(self):
        report = analyze(load_scenario("server"), mode="sample", samples=25, seed=11)
        self.assertEqual(
            sum(row["count"] for row in report["pivotal"]),
            report["pivotal_denominator"],
        )

    def test_A048_safe_and_baseline_overloaded_sample_counts_are_zero(self):
        scenarios = (model([item("a", 1)], capacity=1), model([item("a", 1)], baseline=2, capacity=1))
        for scenario in scenarios:
            report = analyze(scenario, mode="sample", samples=12, seed=8)
            self.assertTrue(all(row["count"] == 0 for row in report["pivotal"]))

    def test_A049_sample_mode_never_computes_sets_or_removals(self):
        for scenario in (model(), model([item("a", 1)], capacity=1)):
            report = analyze(scenario, mode="sample", samples=3, seed=2)
            self.assertIsNone(report["minimal_overload_sets"])
            self.assertEqual(
                report["minimum_removal"],
                {"status": "not-computed", "cost": None, "count": None, "sets": None},
            )

    def test_A050_sample_counts_ignore_input_item_order(self):
        scenario = load_scenario("server")
        reordered = copy.deepcopy(scenario)
        reordered["items"].reverse()
        first = analyze(scenario, mode="sample", samples=75, seed=14)
        second = analyze(reordered, mode="sample", samples=75, seed=14)
        self.assertEqual(
            {row["id"]: row["count"] for row in first["pivotal"]},
            {row["id"]: row["count"] for row in second["pivotal"]},
        )

    def test_A051_sample_defaults_are_recorded(self):
        report = analyze(model(), mode="sample")
        self.assertEqual(report["pivotal_denominator"], 5000)
        self.assertEqual(report["sample_seed"], 7)

    def test_A052_sample_count_and_seed_types_and_bounds_are_checked(self):
        scenario = model([item("a", 1)])
        for samples in (True, 1.0, "1", 0, 100001):
            with self.subTest(samples=samples), self.assertRaises(ValueError):
                analyze(scenario, mode="sample", samples=samples)
        for seed in (True, 1.0, "1", -1, 2**63):
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                analyze(scenario, mode="sample", seed=seed)

    def test_A053_sample_workload_limit_rejects_over_and_accepts_boundary(self):
        scenario = model([item(f"i{index:02}", 0) for index in range(100)])
        with self.assertRaisesRegex(ValueError, "workload"):
            analyze(scenario, mode="sample", samples=50001)
        self.assertEqual(
            analyze(scenario, mode="sample", samples=50000)["pivotal_denominator"],
            50000,
        )

    def test_A054_one_hundred_item_sample_smoke(self):
        scenario = model([item(f"i{index:02}", 1) for index in range(100)], capacity=50)
        report = analyze(scenario, mode="sample", samples=20, seed=7)
        self.assertEqual(len(report["pivotal"]), 100)
        self.assertEqual(report["pivotal_denominator"], 20)
        self.assertEqual(sum(row["count"] for row in report["pivotal"]), 20)

    def test_A055_zero_item_sampling_uses_sample_count_denominator(self):
        report = analyze(model(), mode="sample", samples=19, seed=0)
        self.assertEqual(report["pivotal"], [])
        self.assertEqual(report["pivotal_denominator"], 19)


class SensitivityAcceptance(unittest.TestCase):
    def test_A056_capacities_are_sorted_and_input_is_unchanged(self):
        scenario = load_scenario("server")
        before = copy.deepcopy(scenario)
        report = analyze_sensitivity(scenario, [110, 90, 100])
        self.assertEqual([row["capacity"] for row in report["results"]], [90, 100, 110])
        self.assertEqual(scenario, before)

    def test_A057_each_sensitivity_result_matches_standalone_exact_analysis(self):
        scenario = load_scenario("server")
        report = analyze_sensitivity(scenario, [90, 100, 110])
        for result in report["results"]:
            revised = copy.deepcopy(scenario)
            revised["capacity"] = result["capacity"]
            exact = analyze(revised)
            self.assertEqual(result["total"], exact["total"])
            self.assertEqual(result["status"], exact["status"])
            self.assertEqual(
                result["minimal_overload_count"], len(exact["minimal_overload_sets"])
            )
            self.assertEqual(
                result["minimum_removal_cost"], exact["minimum_removal"]["cost"]
            )
            self.assertEqual(
                {row["id"]: row["count"] for row in result["pivotal"]},
                {row["id"]: row["count"] for row in exact["pivotal"]},
            )

    def test_A058_sensitivity_handles_baseline_total_and_above_total_capacities(self):
        scenario = load_scenario("server")
        rows = analyze_sensitivity(scenario, [71, 72, 121, 125])["results"]
        self.assertEqual([row["status"] for row in rows], [
            "baseline-overloaded", "overloaded", "safe", "safe"
        ])
        self.assertEqual(rows[1]["capacity"], scenario["baseline"])
        self.assertEqual(rows[2]["capacity"], 121)

    def test_A059_server_sensitivity_has_expected_coalition_and_removal_costs(self):
        rows = analyze_sensitivity(load_scenario("server"), [90, 100, 110])["results"]
        self.assertEqual([row["minimal_overload_count"] for row in rows], [5, 3, 1])
        self.assertEqual([row["minimum_removal_cost"] for row in rows], [10, 8, 4])

    def test_A060_pivotal_counts_may_change_with_capacity(self):
        rows = analyze_sensitivity(load_scenario("server"), [90, 100, 110])["results"]
        counts = [
            {entry["id"]: entry["count"] for entry in result["pivotal"]}
            for result in rows
        ]
        self.assertTrue(any(counts[0][key] != counts[1][key] for key in counts[0]))
        self.assertTrue(any(counts[1][key] != counts[2][key] for key in counts[1]))

    def test_A061_sensitivity_rejects_empty_duplicate_excess_invalid_capacities(self):
        scenario = load_scenario("server")
        for capacities in ([], [1, 1], list(range(11)), [True], [1.5], [-1], [MAX_VALUE + 1]):
            with self.subTest(capacities=capacities), self.assertRaises(ValueError):
                analyze_sensitivity(scenario, capacities)

    def test_A062_sensitivity_enforces_exact_item_limit(self):
        with self.assertRaisesRegex(ValueError, "16"):
            analyze_sensitivity(model([item(f"i{index:02}", 1) for index in range(17)]), [1])

    def test_A063_sensitivity_schema_order_and_json_only_rendering(self):
        report = analyze_sensitivity(load_scenario("server"), [100, 90])
        self.assertEqual(
            list(report),
            ["schema_version", "scenario", "title", "mode", "results"],
        )
        self.assertEqual(list(report["results"][0]), [
            "capacity", "total", "excess", "headroom", "status", "observed_trigger",
            "minimal_overload_count", "minimum_removal_cost", "pivotal",
        ])
        self.assertTrue(render_json(report).endswith("\n"))
        for renderer in (render_text, render_csv, render_html):
            with self.subTest(renderer=renderer.__name__), self.assertRaises(ValueError):
                renderer(report)


class CliAndReportsAcceptance(unittest.TestCase):
    def test_A064_list_outputs_sorted_bundles_from_arbitrary_cwd(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_cli("list", cwd=directory)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.decode(), "budget\ncontrol\nserver\ntime\n")
        self.assertEqual(result.stderr, b"")

    def test_A065_default_cli_text_succeeds_for_overloaded_model(self):
        result = run_cli("analyze", "server")
        self.assertEqual(result.returncode, 0)
        self.assertIn(b"Status: overloaded", result.stdout)
        self.assertIn(DISCLAIMER.encode(), result.stdout)

    def test_A066_cli_json_and_csv_match_server_golden_fixtures(self):
        json_result = run_cli("analyze", "server", "--format", "json")
        csv_result = run_cli("analyze", "server", "--format", "csv")
        self.assertEqual(json_result.returncode, 0)
        self.assertEqual(csv_result.returncode, 0)
        self.assertEqual(json_result.stdout, (EXAMPLES / "expected.json").read_bytes())
        self.assertEqual(csv_result.stdout, (EXAMPLES / "expected.csv").read_bytes())

    def test_A067_cli_sample_html_and_sensitivity_json_are_valid(self):
        sampled = run_cli(
            "analyze", "server", "--mode", "sample", "--samples", "12",
            "--seed", "3", "--format", "html"
        )
        sensitivity = run_cli(
            "sensitivity", "server", "--capacity", "90", "--capacity", "100"
        )
        self.assertEqual(sampled.returncode, 0, sampled.stderr.decode())
        self.assertIn(b"<html lang=\"en\">", sampled.stdout)
        self.assertIn(SAMPLE_NOTE.encode(), sampled.stdout)
        self.assertEqual(sensitivity.returncode, 0, sensitivity.stderr.decode())
        self.assertEqual(json.loads(sensitivity.stdout)["mode"], "sensitivity")

    def test_A068_invalid_subcommands_formats_and_required_flags_exit_two(self):
        commands = (
            ("unknown",),
            ("analyze", "server", "--format", "xml"),
            ("sensitivity", "server"),
            ("sensitivity", "server", "--capacity", "10", "--format", "text"),
        )
        for command in commands:
            result = run_cli(*command)
            with self.subTest(command=command):
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertTrue(result.stderr)

    def test_A069_cli_rejects_invalid_decimals_and_duplicate_scalars(self):
        commands = (
            ("analyze", "server", "--samples", "-1"),
            ("analyze", "server", "--samples", "١"),
            ("analyze", "server", "--seed", "1", "--seed", "2"),
            ("analyze", "server", "--mode", "exact", "--mode", "sample"),
            ("sensitivity", "server", "--capacity", "+1"),
        )
        for command in commands:
            result = run_cli(*command)
            with self.subTest(command=command):
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")

    def test_A070_cli_rejects_sample_options_in_exact_and_bad_sensitivity_format(self):
        for command in (
            ("analyze", "server", "--samples", "2"),
            ("sensitivity", "server", "--capacity", "100", "--format", "csv"),
        ):
            result = run_cli(*command)
            self.assertEqual(result.returncode, 2, command)

    def test_A071_help_exits_successfully_without_running_analysis(self):
        for command in (("--help",), ("analyze", "--help")):
            result = run_cli(*command)
            self.assertEqual(result.returncode, 0)
            self.assertIn(b"usage:", result.stdout)

    def test_A072_invalid_model_and_io_errors_are_stderr_only_without_tracebacks(self):
        with tempfile.TemporaryDirectory() as directory:
            bad = Path(directory) / "bad.json"
            bad.write_text("{", encoding="utf-8")
            for path in (bad, Path(directory) / "missing.json"):
                result = run_cli("analyze", path)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"Traceback", result.stderr)

    def test_A073_json_is_utf8_stable_and_has_no_runtime_metadata(self):
        first = run_cli("analyze", "server", "--format", "json")
        second = run_cli("analyze", "server", "--format", "json")
        self.assertEqual(first.stdout, second.stdout)
        report = json.loads(first.stdout.decode("utf-8"))
        self.assertEqual(
            list(report),
            [
                "schema_version", "scenario", "title", "mode", "baseline", "capacity",
                "total", "excess", "headroom", "status", "observed_trigger",
                "pivotal_denominator", "sample_seed", "pivotal",
                "minimal_overload_sets", "minimum_removal",
            ],
        )
        self.assertNotIn(b"timestamp", first.stdout.lower())
        self.assertNotIn(b"/workspaces/", first.stdout)

    def test_A074_csv_quotes_lf_and_protects_formula_labels(self):
        dangerous = model([item("a", 1, label="\u2003=SUM(1,2)")], capacity=0)
        rendered = render_csv(analyze(dangerous))
        self.assertNotIn("\r", rendered)
        rows = list(csv.reader(io.StringIO(rendered)))
        self.assertEqual(rows[1][1], "'\u2003=SUM(1,2)")
        quoted = render_csv(analyze(model([item("a", 1, label='a,"b')], capacity=0)))
        self.assertIn('"a,""b"', quoted)
        self.assertEqual(list(csv.reader(io.StringIO(quoted)))[1][1], 'a,"b')

    def test_A075_text_reports_rows_sets_sample_note_and_disclaimer(self):
        exact = render_text(analyze(load_scenario("server")))
        sampled = render_text(analyze(load_scenario("server"), mode="sample", samples=3))
        self.assertIn("Feature A", exact)
        self.assertIn("{a, b}", exact)
        self.assertIn("Minimum-cost removal", exact)
        self.assertIn(DISCLAIMER, exact)
        self.assertIn(SAMPLE_NOTE, sampled)
        self.assertIn("not computed", sampled)

    def test_A076_html_has_accessible_tables_bars_sets_and_disclaimer(self):
        rendered = render_html(analyze(load_scenario("server")))
        self.assertIn('<html lang="en">', rendered)
        self.assertIn("<caption>Pivotal contributions</caption>", rendered)
        self.assertIn('scope="col"', rendered)
        self.assertIn("<progress", rendered)
        self.assertIn("{a, b}", rendered)
        self.assertIn(DISCLAIMER, rendered)

    def test_A077_html_escapes_untrusted_text_and_has_no_script_or_external_assets(self):
        scenario = model(
            [item("a", 1, label='</td><script>alert("x")</script>')],
            capacity=0,
            title='</title><script>alert("title")</script>',
        )
        rendered = render_html(analyze(scenario))
        self.assertNotIn("<script", rendered.lower())
        self.assertIn("&lt;script&gt;", rendered)
        self.assertNotIn("http://", rendered)
        self.assertNotIn("https://", rendered)
        self.assertNotIn("onclick=", rendered.lower())

    def test_A078_empty_and_baseline_overload_rendering_distinguish_sets(self):
        safe = analyze(model())
        overloaded = analyze(model([item("a", 1)], baseline=2, capacity=1))
        self.assertIn("Minimal overload sets: none", render_text(safe))
        self.assertIn("Minimal overload sets: {empty set}", render_text(overloaded))
        self.assertIn("(empty set)", render_html(overloaded))

    def test_A079_renderers_are_pure_deterministic_and_end_in_one_lf(self):
        report = analyze(load_scenario("server"))
        original = copy.deepcopy(report)
        for renderer in (render_text, render_json, render_csv, render_html):
            first = renderer(report)
            self.assertEqual(first, renderer(report))
            self.assertTrue(first.endswith("\n"))
            self.assertFalse(first.endswith("\n\n"))
        self.assertEqual(report, original)

    def test_A080_cli_output_is_utf8_and_lf_on_all_platforms(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unicode.json"
            path.write_text(
                json.dumps(model([item("a", 1, label="繁體中文")], capacity=0), ensure_ascii=False),
                encoding="utf-8",
            )
            result = run_cli("analyze", path, "--format", "text")
        self.assertEqual(result.returncode, 0)
        self.assertIn("繁體中文".encode("utf-8"), result.stdout)
        self.assertNotIn(b"\r", result.stdout)

    def test_A081_imports_are_silent_and_input_strings_are_not_executed(self):
        imported = subprocess.run(
            [sys.executable, "-c", "import last_straw, last_straw.cli"],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual((imported.returncode, imported.stdout, imported.stderr), (0, b"", b""))
        literal = "__import__('urllib.request').urlopen('https://invalid.example')"
        checked = validate_scenario(model([item("a", 1, label=literal)]))
        self.assertEqual(checked["items"][0]["label"], literal)

    def test_A082_original_specification_and_fixture_hashes_are_unchanged(self):
        import hashlib

        for relative, expected in HASHES.items():
            digest = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
            with self.subTest(path=relative):
                self.assertEqual(digest, expected)

    def test_A083_all_bundled_models_pass_exact_and_sensitivity_accounting(self):
        for identifier in ("budget", "control", "server", "time"):
            scenario = load_scenario(identifier)
            report = analyze(scenario)
            reachable = scenario["baseline"] <= scenario["capacity"] < report["total"]
            self.assertEqual(
                sum(row["count"] for row in report["pivotal"]),
                report["pivotal_denominator"] if reachable else 0,
            )
            sensitivity = analyze_sensitivity(
                scenario, [max(0, scenario["capacity"] - 1), scenario["capacity"]]
            )
            for result in sensitivity["results"]:
                is_reachable = (
                    scenario["baseline"] <= result["capacity"] < result["total"]
                )
                self.assertEqual(
                    sum(row["count"] for row in result["pivotal"]),
                    math.factorial(len(scenario["items"])) if is_reachable else 0,
                )


if __name__ == "__main__":
    unittest.main()
