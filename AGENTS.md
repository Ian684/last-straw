# AGENTS.md — Last Straw v0.1.0

## Mission
Build a useful, small offline threshold-analysis tool. Deliver working software, not a plan or a capability experiment. Python 3.10+ standard library, unittest, zero dependencies. Roughly 1500–2500 lines including tests if justified, never a quota. Prioritize correctness, simplicity, and usefulness. Exact subset/pivotal analysis, bounded sampling, and capacity sensitivity only.

## Startup and authority
If only ZIP is present, safely extract root-level files inside the current cloud repository; reject absolute paths, traversal, symlinks and unrelated overwrites. If only AGENTS.md is present, reconstruct the embedded files byte-for-byte (UTF-8 LF, final LF). Verify hashes before and after implementation. Read the complete normative SPEC and ACCEPTANCE. If conflicts occur, report them; never silently change immutable requirements. Do not copy an existing implementation. No feature creep.

## Development sequence and deliverables
1. Inspect current repository and branch, recover task files, verify hashes, implement strict configuration validation. Write validation tests.
2. Implement exact subset analysis and integer pivotal counts. Use independent hand and permutation oracle on server fixture. Implement exact cheapest removal and correct handling of baseline-overload and equality. Do not use factorial permutations in production. Verify edge cases before moving on.
3. Implement deterministic bounded sampling, separate its claims from exact analysis; implement exact sensitivity. Test fixed seeds and independent oracle, including 150+ randomized small cases. No hidden state or runtime writes.
4. Implement CLI, Text/JSON/CSV/HTML reports with escaping and model disclaimers. Verify full golden JSON/key order and CSV bytes, all bundled cases, Unicode, invalid data, sample and sensitivity.
5. Map every A001–A083 to a real named unittest method. Run `python -m unittest discover -v`, `python -m compileall -q last_straw tests`, `git diff --check`; fix failures in same branch. Record actual commands/results, never fabricate. Add independent oracle checks, n=16 exact and n=100 sample smoke. No unnecessary benchmark claims.
6. Add `.github/workflows/ci.yml` on push and pull_request, permissions contents:read, matrix ubuntu-latest/windows-latest/macos-latest × Python 3.10/3.13, fail-fast false, stable supported checkout/setup-python, unittest and compileall; no secrets or third-party dependencies. Add `.gitattributes` LF and `.gitignore` caches. Observe six actual jobs before final review when possible; if approval blocked report exact status. Never claim success without logs.
7. Complete README (quick start, formulas, example output, exact/sample tradeoffs, bounds, model limitations), standard unmodified MIT LICENSE (proposed Copyright (c) 2026 Ian684; owner confirms at merge), CHANGELOG.md v0.1.0 development version, docs/IMPLEMENTATION_REPORT.md (all A-IDs mapped, original hashes, commands/results, CI run links, blockers). Retain normative files and original examples unchanged. Remove only redundant starter archive and obsolete START_HERE if superseded; no generated reports/caches committed.
8. Automatically configure repository description `An offline tool for finding minimal overload combinations, pivotal contributors, and low-cost ways to restore capacity.` and topics `threshold-analysis, combinatorics, decision-support, sensitivity-analysis, resource-management, shapley-value, monte-carlo, python, cli, zero-dependencies` with existing permissions. Preserve other relevant topics and verify actual metadata. Enable GitHub Automatically delete head branches if existing permissions allow. Delete only obsolete project-specific branches after verifying fully merged, not default/protected/active/unmerged or in use by open PR. Prefer auto-deletion after owner merges. If access denied, report exact operation/error and manual alternative; no extra tokens, permissions or extra PR. Do not claim metadata was set by agent if already present.
9. Before final review, record actual CI run IDs/results once in report, link live Actions, treat report as historical snapshot. Report newer CI state in same PR conversation if observable. Never repeatedly edit report to record newer runs, never create another PR or directly modify main solely for post-merge CI. Owner merges after review; verify branch cleanup only if observable. Final PR summary lists delivered scope, actual test results, CI, metadata, limitations, blockers and manual steps. Do not stop at planning.

## Non-negotiable GitHub workflow
Exactly ONE working branch and ONE pull request for all implementation, fixes, tests, and docs. No direct push to main, self-merge, Issues, tags, Releases, extra branches or PRs. Work only in this selected GitHub-hosted repository, never user's local computer, other repositories, credentials/secrets, external accounts or extra tokens. No runtime network, eval/exec, shell, subprocess or writes; tests may use subprocess(sys.executable,shell=False). No dependency installation beyond CI Python setup. No claims of moral responsibility, empirical causality or novel mathematical invention. Do not inflate code or test counts.

## Final structure
`last_straw/` (config.py, engine.py, reports.py, cli.py, __init__.py, __main__.py; subdivide only when useful), `tests/`, `examples/`, `docs/SPEC.md`, `docs/ACCEPTANCE.md`, `docs/IMPLEMENTATION_REPORT.md`, `AGENTS.md`, `README.md`, `LICENSE`, `CHANGELOG.md`, `.github/copilot-instructions.md`, `.github/workflows/ci.yml`, `.gitignore`, `.gitattributes`.

## Immutable SHA-256
- `docs/SPEC.md`: `ad43a527fe26c3180a4d1cdce21afea16a64f7a70780bc52480d11a1ffaa0137`
- `docs/ACCEPTANCE.md`: `7428bdaee69d0daad40e31be5556290163a0ae173da8a14b21c2d98c4ead0f37`
- `examples/server.json`: `5515272f7f54ae946af42a91180259805e6654601ddd3f65ce075e843acbe0ed`
- `examples/time.json`: `ac324889bf5416fc5dc37a4a5b842ddb499119d1468df49f83e1c22685d3e75f`
- `examples/budget.json`: `7b8d5a0e673966c5a65ef06489b92ccb97970575919490d8601b08dc0946f1e0`
- `examples/control.json`: `cc608bbad54f0b1f02d930e2343cbc4b365ab9de8bb819e6b7f4e31e229073bb`
- `examples/expected.json`: `05441307b307bbd08544b2c61c873b7ec28b72bc4d3f979362bb3b80f90f8fcf`
- `examples/expected.csv`: `235a54d4e3a3f36edd718c22d0069628e9cf5efc5c5a80e009e6f7f38f6a3e9a`

## Embedded normative files
Reconstruct missing files from the content between the four-tilde fences, exactly one final LF.

### File: `docs/SPEC.md`

~~~~
# Last Straw v0.1.0 — normative specification

## Purpose and limits
Analyze an additive, nonnegative resource model with a hard capacity. The observed chronological trigger may differ from items that frequently cross the threshold under hypothetical orderings. Report minimal overload coalitions and cheapest removals, not moral responsibility, fault, causal inference, probability of real-world failure, or a forecast. Pivotal share is the Shapley–Shubik-style permutation pivot index for this binary threshold game. Uniform permutations are a modeling assumption, not evidence of actual event-order probabilities. No AI, GUI server, dependencies, telemetry, network, database, or arbitrary formulas. Offline CLI and reusable Python API; standalone HTML is a local report, not a web service. All input values use one user-chosen consistent resource unit; removal cost is a separate consistent unit. No negative contributions, interactions, or time-dependent resources. Do not pad code to reach a line count.

## Input and validation
Strict UTF-8 JSON (optional BOM), regular file <= 256 KiB, bounded read of limit+1. Reject malformed/deep JSON, duplicate keys at any depth, NaN/Infinity, non-UTF8, unknown/missing keys, bool as int, and non-integer numbers. Exact top-level keys: schema_version (integer 1), id, title, baseline, capacity, items. IDs match ASCII `[a-z][a-z0-9-]{0,39}`; case-sensitive. Title and label 1..160 Unicode codepoints, not blank, no ASCII controls including DEL or unpaired surrogate. Baseline and capacity are integers 0..10^12. Items list length 0..100; each has exactly id,label,weight,removal_cost, unique ID; weight and removal_cost integers 0..10^12. Zero values are valid. Preserve input item order for observed chronology; canonical output order is specified separately. No implicit defaults or arbitrary code. API validation returns a defensive copy. Explicit file paths or bundled scenario IDs (bundled ID wins): budget, control, server, time. Bundled data resolves relative to module, not cwd.

## Mathematics
Let b=baseline, c=capacity, w_i=weight, k_i=removal cost. Full total T=b+sum(w_i). Safe means <=c; overload means strictly >c. Status: `baseline-overloaded` if b>c; else `overloaded` if T>c; otherwise `safe`. Excess=max(0,T-c); headroom=max(0,c-T). Observed trigger: first item in input order making cumulative total >c; null when baseline is already overloaded or total is safe. An observed trigger is chronology, not blame. A subset S overloads iff b+sum(w_i for i in S)>c. A minimal overload set overloads and removing ANY one member makes it safe. Because weights are nonnegative, this single-removal condition is equivalent to inclusion minimality. If b>c, the sole minimal overload set is the empty set; if safe, none. Zero-weight items cannot belong to nonempty minimal sets. A removal set R is feasible iff T-sum(w_i for i in R)<=c. Optimize lexicographically (total removal cost, cardinality); return every tied optimal set. If safe, cost=0,count=0,sets=[[]]; if baseline overloaded, no feasible removal, cost/count=null, sets=[]. Never substitute a heuristic for exact minimum.

## Exact mode (default, n<=16)
Reject n>16 in exact mode with a useful instruction to use --mode sample. Enumerate subsets with bit masks or equivalent, precompute integer subset weight/cost/cardinality; O(n*2^n) time and O(2^n) working memory excluding output. Do not enumerate n! permutations in production. For each item i and subset S excluding i, i is pivotal when b+sum(S)<=c and b+sum(S)+w_i>c. Add |S|!*(n-|S|-1)! to its count; common denominator n! (including 0!=1). Counts are exact integers. When status overloaded, sum counts=denominator; otherwise all zero (including baseline-overloaded). Share=count/denominator displayed as six decimal places, half-up via integer division (remainder*2>=denominator rounds up). No float in exact share calculation, no forced adjustment of rounded shares. Sort pivotal rows by descending count then ascending ID; zero counts shown. For both kinds of sets, each inner list sorted by ID, outer list sorted by (length, tuple of IDs). Do not truncate; bounded n makes results finite. Baseline-overloaded and safe may short circuit without changing output. For removal optimize cost then cardinality, not amount removed. Do not treat exact equality as overload.

## Sample mode (explicit, n<=100)
Analyze pivotal shares by sampling uniform permutations with deterministic pseudo-randomness; no exact minimal-set or removal claims. User chooses sample count 1..100000 (default 5000) and seed 0..2^63-1 (default 7). Reject if n*samples>5,000,000. For each sample index t=0..samples-1, start IDs in ascending order. Fisher–Yates j=n-1..1, choose index u in [0,j] using rejection sampling: message ASCII `last-straw-v1|{seed}|{t}|{j}|{attempt}` (attempt starts 0 per j); SHA-256 digest interpreted as unsigned big-endian 256-bit integer d. Let L=2^256-(2^256 mod (j+1)); accept d<L, u=d mod (j+1); otherwise increment attempt. Swap j and u. Scan until first strict overload; increment only that item's count. If baseline already overloaded or full total safe, no pivot; counts all zero. Common denominator is sample count even if no pivot. Use exact integer half-up rendering of empirical proportions, same row ordering as exact. `minimal_overload_sets` is null and minimum_removal is {status:"not-computed",cost:null,count:null,sets:null} in sample mode for ALL statuses. Output sample_seed and denominator. Do not silently switch modes. Do not call sampled shares exact, do not invent confidence guarantees, do not claim sampling solves minimal subsets. Hash deterministic draws are used for reproducibility, not security. Input permutation cannot change sample counts (sort IDs first), but may change observed trigger. Exact and sample results never imply actual event order likelihood.

## Sensitivity mode
`analyze_sensitivity(scenario, capacities)` exact-only, n<=16; 1..10 unique capacities integers 0..10^12, reject bool, sort ascending. Evaluate a defensive copy with each capacity and exact analysis, preserve original scenario. Return {schema_version:1,scenario:id,title:title,mode:"sensitivity",results:[{capacity,total,excess,headroom,status,observed_trigger,minimal_overload_count,minimum_removal_cost,pivotal:[{id,count,denominator,share}]}]}. Results ordered capacity ascending, pivotal order as exact analysis. `minimum_removal_cost` null when baseline overloaded. JSON only for v0.1 sensitivity CLI, no repeated report blobs. No sample sensitivity; no claim that a discrete grid finds continuous critical points. May reuse subset tables; no need advanced optimization.

## Exact report schema (key order normative)
```
{"schema_version":1,"scenario":"server","title":"...","mode":"exact","baseline":72,"capacity":100,"total":121,"excess":21,"headroom":0,"status":"overloaded","observed_trigger":"b","pivotal_denominator":24,"sample_seed":null,"pivotal":[{"id":"a","label":"Feature A","weight":18,"removal_cost":7,"count":10,"share":"0.416667"}],"minimal_overload_sets":[["a","b"]],"minimum_removal":{"status":"feasible","cost":8,"count":2,"sets":[["a","d"]]}}
```
This is an illustrative partial structure, not normative server values; see examples/expected.json for the complete exact answer. Use status `feasible` for safe or fixable exact case, `infeasible` for baseline overloaded, `not-computed` for sample. Numeric fields integers except six-decimal share string and defined nulls. All lists and keys deterministic. No timestamps, machine paths or random hidden state. Sensitivity schema as above. JSON dumps ensure_ascii=False,indent=2,allow_nan=False + LF.

## Public API and CLI
`last_straw.config.validate_scenario(obj)->dict`, `load_scenario(path)->dict`; `last_straw.engine.analyze(scenario, mode="exact", samples=None, seed=None)->dict`; `analyze_sensitivity(scenario,capacities)->dict`; `last_straw.reports.render_text(report)`, `render_json(report)`, `render_csv(report)`, `render_html(report)`; `last_straw.cli.main(argv=None)->int`. Invalid model/arguments raise ValueError; file I/O may propagate to CLI. API rejects samples/seed in exact mode; sample None defaults 5000 and 7; all public APIs do not mutate inputs. All renderers accept normal analysis reports; sensitivity supports JSON only (others ValueError). Imports silent with no work, side effects or writes.
```
python -m last_straw list
python -m last_straw analyze server --format text
python -m last_straw analyze examples/server.json --format json
python -m last_straw analyze server --mode sample --samples 5000 --seed 7 --format html
python -m last_straw sensitivity server --capacity 90 --capacity 100 --capacity 110
```
`list` sorted bundled IDs one per line, no extra flags except help. `analyze MODEL` options --mode exact|sample default exact; --samples, --seed only sample; --format text|json|csv|html default text. `sensitivity MODEL` repeated required --capacity, no --format except optional `--format json`; default JSON. Numeric CLI args ASCII unsigned decimal, leading zeros allowed; no sign/space/exponent/nonASCII. Reject repeated scalar options (argparse default last-wins insufficient; implement explicit tracking); repeated --capacity allowed but duplicate values rejected. No output-file option, use redirection. Exit 0 on valid reports including overload, 2 on input/argument/I/O errors with useful stderr, empty stdout, no traceback for invalid user data. Help exits 0. UTF-8 LF with one final newline. Tests may use subprocess(sys.executable,shell=False); runtime never uses subprocess, eval/exec, network, writes, or shell.

## Reports
CSV: header `id,label,weight,removal_cost,pivotal_count,pivotal_denominator,pivotal_share`, one row per pivotal item in report order; header only for no items. Standard csv.writer LF. Prefix apostrophe to label if first non-whitespace char is =,+,-,@ for spreadsheet injection protection. JSON/text/HTML preserve original label. Text: scenario title, mode, all resource totals, status, observed trigger or none, denominator/seed where relevant, every pivotal row, all minimal sets and optimal removal plans (including empty set distinguished from none); sample explicitly reports not computed. HTML: self-contained UTF-8 document, lang=en, title, accessible tables with headers/captions, all same data as Text, pivotal share bars (use numeric safe values; label with exact shown share), native details for potentially large set lists; no JS, external URLs/resources, remote fonts, inline event handlers or raw user HTML. Escape all user values using html.escape(...,quote=True), never use user data in CSS/attributes except escaped text and bounded numeric bars. Both text and HTML include literal disclaimer `Pivotal shares are conditional on hypothetical uniform orderings; they do not establish real-world causation or blame.` Sample additionally label `Monte Carlo estimate; minimal sets and removal optimization not computed.` Sensitivity JSON documented as model-only. Deterministic pure renderers, no ANSI, one terminal LF. Avoid invented totals or a single composite blame score.

## Acceptance and product boundaries
Bundle four synthetic scenarios unchanged. Validate golden JSON structurally (including key/list order) and CSV exact bytes. Include independently written brute-permutation oracle for >=150 fixed-seed random small cases (n<=7; include zero weights, safe and baseline overloaded, varied costs, threshold equality), and independent subset/removal oracle for same cases. Oracle must not call production math to compute expectations. Include sample fixed-seed reproducibility, independent shuffle oracle, and a deterministic tolerance case (server 20000 samples seed 7, each share within 0.03 of exact); never assert stochastic outcomes without fixed seed. Include n=16 stress and n=100 sampling smoke, no brittle wall-clock assertion. Document complexity and limits, synthetic examples, exact vs sample, cost semantics, non-causal scope. Python 3.10+ standard library only. Product quality over code volume; target roughly 1500–2500 lines including tests if useful, not a quota.
~~~~

### File: `docs/ACCEPTANCE.md`

~~~~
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
~~~~

### File: `examples/server.json`

~~~~
{
  "schema_version": 1,
  "id": "server",
  "title": "Server memory (GB)",
  "baseline": 72,
  "capacity": 100,
  "items": [
    {
      "id": "a",
      "label": "Feature A",
      "weight": 18,
      "removal_cost": 7
    },
    {
      "id": "b",
      "label": "Feature B",
      "weight": 16,
      "removal_cost": 5
    },
    {
      "id": "c",
      "label": "Feature C",
      "weight": 12,
      "removal_cost": 4
    },
    {
      "id": "d",
      "label": "Feature D",
      "weight": 3,
      "removal_cost": 1
    }
  ]
}
~~~~

### File: `examples/time.json`

~~~~
{
  "schema_version": 1,
  "id": "time",
  "title": "Weekly time (hours)",
  "baseline": 22,
  "capacity": 40,
  "items": [
    {
      "id": "meeting",
      "label": "Meetings",
      "weight": 6,
      "removal_cost": 3
    },
    {
      "id": "project",
      "label": "Project",
      "weight": 12,
      "removal_cost": 8
    },
    {
      "id": "support",
      "label": "Support",
      "weight": 7,
      "removal_cost": 5
    },
    {
      "id": "admin",
      "label": "Admin",
      "weight": 3,
      "removal_cost": 1
    }
  ]
}
~~~~

### File: `examples/budget.json`

~~~~
{
  "schema_version": 1,
  "id": "budget",
  "title": "Project budget (units)",
  "baseline": 35,
  "capacity": 60,
  "items": [
    {
      "id": "design",
      "label": "Design",
      "weight": 12,
      "removal_cost": 4
    },
    {
      "id": "build",
      "label": "Build",
      "weight": 16,
      "removal_cost": 9
    },
    {
      "id": "review",
      "label": "Review",
      "weight": 8,
      "removal_cost": 3
    },
    {
      "id": "extras",
      "label": "Extras",
      "weight": 5,
      "removal_cost": 2
    }
  ]
}
~~~~

### File: `examples/control.json`

~~~~
{
  "schema_version": 1,
  "id": "control",
  "title": "Exactly at capacity",
  "baseline": 5,
  "capacity": 10,
  "items": [
    {
      "id": "a",
      "label": "Task A",
      "weight": 3,
      "removal_cost": 1
    },
    {
      "id": "b",
      "label": "Task B",
      "weight": 2,
      "removal_cost": 1
    },
    {
      "id": "zero",
      "label": "Zero contribution",
      "weight": 0,
      "removal_cost": 0
    }
  ]
}
~~~~

### File: `examples/expected.json`

~~~~
{
  "schema_version": 1,
  "scenario": "server",
  "title": "Server memory (GB)",
  "mode": "exact",
  "baseline": 72,
  "capacity": 100,
  "total": 121,
  "excess": 21,
  "headroom": 0,
  "status": "overloaded",
  "observed_trigger": "b",
  "pivotal_denominator": 24,
  "sample_seed": null,
  "pivotal": [
    {
      "id": "a",
      "label": "Feature A",
      "weight": 18,
      "removal_cost": 7,
      "count": 10,
      "share": "0.416667"
    },
    {
      "id": "b",
      "label": "Feature B",
      "weight": 16,
      "removal_cost": 5,
      "count": 6,
      "share": "0.250000"
    },
    {
      "id": "c",
      "label": "Feature C",
      "weight": 12,
      "removal_cost": 4,
      "count": 6,
      "share": "0.250000"
    },
    {
      "id": "d",
      "label": "Feature D",
      "weight": 3,
      "removal_cost": 1,
      "count": 2,
      "share": "0.083333"
    }
  ],
  "minimal_overload_sets": [
    [
      "a",
      "b"
    ],
    [
      "a",
      "c"
    ],
    [
      "b",
      "c",
      "d"
    ]
  ],
  "minimum_removal": {
    "status": "feasible",
    "cost": 8,
    "count": 2,
    "sets": [
      [
        "a",
        "d"
      ]
    ]
  }
}
~~~~

### File: `examples/expected.csv`

~~~~
id,label,weight,removal_cost,pivotal_count,pivotal_denominator,pivotal_share
a,Feature A,18,7,10,24,0.416667
b,Feature B,16,5,6,24,0.250000
c,Feature C,12,4,6,24,0.250000
d,Feature D,3,1,2,24,0.083333
~~~~
