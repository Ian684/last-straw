# Last Straw

Last Straw is a small, offline Python tool for analyzing additive resource
thresholds. It identifies minimal overload combinations, estimates or computes
which items are pivotal under hypothetical item orderings, and finds the
lowest-cost set of items to remove to restore capacity.

It reports a model, not fault or causation. In particular, pivotal shares are
conditional on hypothetical uniform orderings; they are not probabilities of
real-world failure or evidence about what caused an observed event. The
chronological observed trigger is shown separately.

## Requirements and quick start

Python 3.10 or later; the application and tests use only the standard library.
Run from the repository root:

```console
python -m last_straw list
python -m last_straw analyze server
python -m last_straw analyze examples/server.json --format json
python -m last_straw analyze server --mode sample --samples 5000 --seed 7 --format html
python -m last_straw sensitivity server --capacity 90 --capacity 100 --capacity 110
python -m unittest discover -v
```

The four bundled examples (`budget`, `control`, `server`, and `time`) are
synthetic. A model file may also be supplied by path. JSON input is limited to
256 KiB and 100 items. All resource values must use one consistent unit;
removal costs use their own consistent unit.

## Model and exact analysis

The model has a baseline `b`, capacity `c`, and nonnegative item weights
`w_i`. The total is `T = b + sum(w_i)`. A threshold is crossed only when the
total is strictly greater than capacity; equality is safe.

Exact mode is the default and supports at most 16 items. It reports every
inclusion-minimal subset whose addition to the baseline overloads the model.
For each item, its exact pivotal count is the number of item permutations in
which it first changes a safe prefix into an overloaded prefix. Counts use
integer subset enumeration and are divided by `n!` for the displayed share;
no `n!` permutations are enumerated by the production engine. Exact analysis
uses `O(n * 2^n)` time and `O(2^n)` working memory, excluding output lists.

The observed trigger is the first item in input order that crosses the
threshold. It is chronological information and may differ from the pivotal
ranking. A safe model has no minimal overload sets. If the baseline alone
exceeds capacity, the empty set is the sole minimal overload set and removal
is infeasible because no item removal can change the baseline.

Removal optimization asks which set of items to remove so the remaining total
is at most capacity. It minimizes total removal cost first and the number of
removed items second, returning all tied optima. It does not minimize removed
weight or infer that cost measures social value.

## Sampling and sensitivity

Sample mode supports at most 100 items and estimates pivotal shares using
uniform permutations. Defaults are 5,000 samples and seed 7; choose
`--samples` (1–100,000) and `--seed` (0–2^63-1) to reproduce an analysis. The
item-sample workload is capped at 5,000,000. Deterministic SHA-256-based
Fisher–Yates draws make results repeatable; the hash is for reproducibility,
not security. Sample mode does **not** compute minimal overload sets or
removal optimizations, even for safe models, and provides no confidence
guarantee.

Sensitivity mode evaluates 1–10 distinct capacities exactly and returns JSON
rows in ascending capacity order. Its discrete grid does not identify
continuous critical points. Example:

```console
python -m last_straw sensitivity server --capacity 90 --capacity 100 --capacity 110
```

## Input and reports

Scenario objects have exactly these top-level fields:
`schema_version`, `id`, `title`, `baseline`, `capacity`, and `items`. Each item
has exactly `id`, `label`, `weight`, and `removal_cost`. IDs use lowercase
ASCII letters, digits, and hyphens; values are integers from 0 through
1,000,000,000,000. Labels are nonblank and limited to 160 Unicode codepoints.

Analysis reports are available as text, JSON, CSV, or a self-contained HTML
document. CSV labels are protected against spreadsheet formula injection.
Sensitivity output is JSON only. Outputs are deterministic, contain no
timestamps or machine-specific paths, and are written to standard output;
redirect them if a file is needed.

```console
python -m last_straw analyze server --format csv > server.csv
python -m last_straw analyze server --format html > server.html
```

The model excludes negative contributions, interactions, time-varying
resources, empirical event-order probabilities, and causal inference. Use
results as transparent decision support, not as a blame score or forecast.
