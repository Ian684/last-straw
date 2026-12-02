# Last Straw v0.1.0 — mandatory acceptance
Each numbered criterion must map to a distinct named unittest method. Multiple assertions/subtests allowed. No skipped/xfail/placeholders. Record actual outcomes; do not weaken the model, fixtures or acceptance.

## Validation
- A001: Load all four bundled scenarios and check distinct IDs; server exact fixture is valid.
- A002: UTF-8 BOM and Traditional Chinese labels round-trip.
- A003: Malformed JSON, invalid UTF-8, deep nesting rejected cleanly.
- A004: Duplicate keys at top and nested levels rejected.
- A005: NaN and Infinity rejected.
- A006: Missing and unknown top-level/item keys rejected.
- A007: Boolean, float, string and null rejected in each integer field.
- A008: Invalid schema version rejected.
- A009: Invalid, overlong, Unicode and uppercase IDs rejected.
- A010: Blank/overlong/control/surrogate labels rejected.
- A011: Duplicate item IDs rejected.
- A012: Baseline/capacity/weight/cost negative and above 10^12 rejected; endpoints accepted.
- A013: Zero items and 100 items accepted; 101 rejected.
- A014: Oversize, directory, missing path and nonregular inputs fail cleanly.
- A015: Validation returns defensive copy; no mutation.

## Exact
- A016: Server golden JSON matches complete expected fixture including key order.
- A017: Server golden CSV exactly matches bytes.
- A018: Full total, excess, headroom and strict equality status.
- A019: Observed trigger matches input order; reordered inputs change trigger only, not pivotal counts or sets.
- A020: Safe model with capacity equal total has zero pivots and no overload sets.
- A021: Baseline overloaded returns empty minimal set and infeasible removal, zero pivots.
- A022: Empty model safe returns denominator 1 and empty pivotal rows.
- A023: Empty model baseline overloaded returns denominator 1, no trigger.
- A024: Single item exactly threshold safe; strictly above threshold pivotal count 1.
- A025: Zero-weight items never pivotal or in nonempty minimal sets.
- A026: Zero-cost removal ties resolved by minimum cardinality.
- A027: Every tied cost-and-cardinality optimal removal returned.
- A028: Cheapest removal not necessarily largest weight; verify with counterexample.
- A029: Server minimal overload sets are A+B, A+C, B+C+D exactly (lowercase IDs).
- A030: Every reported minimal set fails when one member removed.
- A031: Nonminimal overload supersets excluded.
- A032: Symmetric equal-weight items receive equal count and alphabetical ranking.
- A033: Asymmetric weights give expected nonuniform count by brute permutations.
- A034: Counts sum to n! iff overload reachable from safe baseline; otherwise zero.
- A035: Exact half-up six-place formatting including ties and zero.
- A036: Set ordering by length then lexicographic ID; row ordering count then ID.
- A037: 150+ seeded small cases compare exact counts with independent permutation oracle.
- A038: 150+ seeded small cases compare sets and removal with independent subset oracle.
- A039: Exact n=16 stress completes with correct counts and invariants; no timing claim.
- A040: Exact n=17 rejects with sample-mode hint.
- A041: Large integer resource values preserve exact threshold behavior.
- A042: Exact mode rejects sample or seed arguments.
- A043: Analyze does not mutate model or previous reports.

## Sample
- A044: Fixed seed/sample count produce identical reports.
- A045: Independent SHA-256 Fisher–Yates oracle matches first several sample pivot counts.
- A046: Server 20000 samples seed 7 each share within 0.03 of exact.
- A047: Sample counts sum to denominator for reachable overload.
- A048: Safe and baseline-overloaded sample counts all zero.
- A049: Sample minimal sets null and removal not-computed even on safe model.
- A050: Input order does not change sample counts.
- A051: Default sample count 5000 and seed 7 recorded.
- A052: Sample/seed invalid type and bounds rejected.
- A053: Workload >5 million rejected before draws; boundary accepted by validation.
- A054: 100-item small-sample smoke; no exact enumeration.
- A055: Zero-item sample valid, no pivots, denominator equals sample count.

## Sensitivity
- A056: Capacity inputs sorted ascending and original scenario unchanged.
- A057: Each sensitivity row matches a separate exact analysis.
- A058: Capacity below baseline, equal baseline, equal full total and above total handled.
- A059: Minimal overload count and minimum removal cost correct for server thresholds.
- A060: Pivotal counts can change with capacity, no monotonicity claim.
- A061: Empty, duplicate, >10 capacities, noninteger and out-of-range rejected.
- A062: Exact limit enforced for sensitivity.
- A063: Sensitivity schema and row order exact; non-JSON renderers reject.

## CLI and reports
- A064: List outputs four sorted IDs and works from arbitrary cwd with import path.
- A065: Analyze default exact text, success exit even overloaded.
- A066: CLI server JSON and CSV match golden fixture.
- A067: CLI sample HTML and sensitivity JSON valid.
- A068: Invalid subcommands/formats/required flags fail exit 2.
- A069: Invalid decimal CLI inputs and duplicate scalar options fail exit 2.
- A070: Exact mode rejects sample args; sensitivity rejects invalid format.
- A071: Help exits zero without analysis.
- A072: CLI invalid model/I/O failures stderr only and no traceback.
- A073: JSON UTF-8, deterministic key order, no timestamps or machine paths.
- A074: CSV LF escaping and formula injection protection for leading whitespace.
- A075: Text includes all rows, statuses, sets, sample label and disclaimer.
- A076: HTML includes accessible tables, bars, all sets, mode and disclaimer.
- A077: HTML safely escapes untrusted labels/title and contains no external resources or script.
- A078: Empty item and baseline overload rendering distinguish empty set from no sets.
- A079: All renderers pure, deterministic, one final LF.
- A080: CLI UTF-8 output and LF across platforms.
- A081: Public imports silent; input strings not executed or fetched.
- A082: Immutable spec and fixture hashes match original package.
- A083: All four bundled scenarios execute exact and sensitivity with accounting invariants.
