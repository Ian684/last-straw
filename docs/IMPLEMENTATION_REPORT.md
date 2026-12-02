# Last Straw v0.1.0 implementation report

## Delivered

Implemented the offline standard-library package, strict JSON validation,
exact subset and pivotal analysis, deterministic bounded sampling, exact
capacity sensitivity, CLI, and deterministic Text/JSON/CSV/HTML reports.
Added synthetic-example documentation, the MIT license, development changelog,
and six-environment GitHub Actions CI. The original task archive and obsolete
starter note were removed after safe extraction; normative files and examples
remain unchanged.

## Acceptance and local verification

All 83 acceptance criteria have distinct named methods in
`tests/test_acceptance.py`. The fixed-seed tests compare 160 independently
generated cases against a brute-permutation oracle and 160 independently
generated cases against a subset/removal oracle. Both oracle implementations
compute expected results independently of production analysis code.

| Criterion | Test method |
|---|---|
| A001 | `test_A001_loads_all_bundles_and_server_model` |
| A002 | `test_A002_utf8_bom_and_traditional_chinese_round_trip` |
| A003 | `test_A003_rejects_malformed_encoding_and_deep_json` |
| A004 | `test_A004_rejects_duplicate_keys_at_every_depth` |
| A005 | `test_A005_rejects_nonfinite_json_constants` |
| A006 | `test_A006_requires_exact_top_level_and_item_keys` |
| A007 | `test_A007_rejects_bool_float_string_and_null_integer_fields` |
| A008 | `test_A008_rejects_invalid_schema_version` |
| A009 | `test_A009_rejects_invalid_overlong_unicode_and_uppercase_ids` |
| A010 | `test_A010_rejects_blank_overlong_control_and_surrogate_labels` |
| A011 | `test_A011_rejects_duplicate_item_ids` |
| A012 | `test_A012_checks_numeric_bounds_and_accepts_endpoints` |
| A013 | `test_A013_accepts_zero_and_one_hundred_items_but_not_one_hundred_one` |
| A014 | `test_A014_rejects_oversize_directory_missing_and_nonregular_paths` |
| A015 | `test_A015_validation_returns_a_defensive_copy` |
| A016 | `test_A016_server_report_matches_complete_golden_json_and_key_order` |
| A017 | `test_A017_server_csv_matches_golden_bytes` |
| A018 | `test_A018_totals_excess_headroom_and_strict_equality` |
| A019 | `test_A019_input_order_changes_trigger_only` |
| A020 | `test_A020_capacity_equal_to_total_is_safe` |
| A021 | `test_A021_baseline_overload_has_empty_coalition_and_infeasible_removal` |
| A022 | `test_A022_empty_safe_model_has_unit_denominator` |
| A023 | `test_A023_empty_baseline_overloaded_model_has_no_trigger` |
| A024 | `test_A024_single_item_equality_is_safe_and_strict_excess_is_pivotal` |
| A025 | `test_A025_zero_weights_never_pivotal_or_in_nonempty_minimal_sets` |
| A026 | `test_A026_zero_cost_removals_use_cardinality_as_tiebreaker` |
| A027 | `test_A027_returns_all_cost_and_cardinality_tied_removals` |
| A028 | `test_A028_cheapest_removal_need_not_be_largest_weight` |
| A029 | `test_A029_server_minimal_overload_sets_are_exact` |
| A030 | `test_A030_every_minimal_set_becomes_safe_when_any_member_is_removed` |
| A031 | `test_A031_nonminimal_overload_supersets_are_excluded` |
| A032 | `test_A032_symmetric_items_have_equal_counts_and_alphabetical_ranking` |
| A033 | `test_A033_asymmetric_pivotal_counts_match_brute_permutations` |
| A034 | `test_A034_count_accounting_matches_reachable_overload` |
| A035 | `test_A035_exact_share_uses_half_up_six_place_format_and_zero` |
| A036 | `test_A036_sets_and_rows_follow_canonical_order` |
| A037 | `test_A037_160_seeded_cases_match_independent_permutation_oracle` |
| A038 | `test_A038_160_seeded_cases_match_independent_subset_and_removal_oracle` |
| A039 | `test_A039_exact_analysis_handles_sixteen_items` |
| A040 | `test_A040_exact_mode_rejects_seventeen_items_with_sample_hint` |
| A041 | `test_A041_large_integer_values_keep_exact_threshold_semantics` |
| A042 | `test_A042_exact_mode_rejects_sample_and_seed_arguments` |
| A043 | `test_A043_analysis_does_not_mutate_model_or_prior_reports` |
| A044 | `test_A044_fixed_seed_and_sample_count_are_reproducible` |
| A045 | `test_A045_sample_pivots_match_independent_sha256_shuffle_oracle` |
| A046 | `test_A046_server_twenty_thousand_samples_are_within_tolerance` |
| A047 | `test_A047_reachable_sample_counts_sum_to_sample_denominator` |
| A048 | `test_A048_safe_and_baseline_overloaded_sample_counts_are_zero` |
| A049 | `test_A049_sample_mode_never_computes_sets_or_removals` |
| A050 | `test_A050_sample_counts_ignore_input_item_order` |
| A051 | `test_A051_sample_defaults_are_recorded` |
| A052 | `test_A052_sample_count_and_seed_types_and_bounds_are_checked` |
| A053 | `test_A053_sample_workload_limit_rejects_over_and_accepts_boundary` |
| A054 | `test_A054_one_hundred_item_sample_smoke` |
| A055 | `test_A055_zero_item_sampling_uses_sample_count_denominator` |
| A056 | `test_A056_capacities_are_sorted_and_input_is_unchanged` |
| A057 | `test_A057_each_sensitivity_result_matches_standalone_exact_analysis` |
| A058 | `test_A058_sensitivity_handles_baseline_total_and_above_total_capacities` |
| A059 | `test_A059_server_sensitivity_has_expected_coalition_and_removal_costs` |
| A060 | `test_A060_pivotal_counts_may_change_with_capacity` |
| A061 | `test_A061_sensitivity_rejects_empty_duplicate_excess_invalid_capacities` |
| A062 | `test_A062_sensitivity_enforces_exact_item_limit` |
| A063 | `test_A063_sensitivity_schema_order_and_json_only_rendering` |
| A064 | `test_A064_list_outputs_sorted_bundles_from_arbitrary_cwd` |
| A065 | `test_A065_default_cli_text_succeeds_for_overloaded_model` |
| A066 | `test_A066_cli_json_and_csv_match_server_golden_fixtures` |
| A067 | `test_A067_cli_sample_html_and_sensitivity_json_are_valid` |
| A068 | `test_A068_invalid_subcommands_formats_and_required_flags_exit_two` |
| A069 | `test_A069_cli_rejects_invalid_decimals_and_duplicate_scalars` |
| A070 | `test_A070_cli_rejects_sample_options_in_exact_and_bad_sensitivity_format` |
| A071 | `test_A071_help_exits_successfully_without_running_analysis` |
| A072 | `test_A072_invalid_model_and_io_errors_are_stderr_only_without_tracebacks` |
| A073 | `test_A073_json_is_utf8_stable_and_has_no_runtime_metadata` |
| A074 | `test_A074_csv_quotes_lf_and_protects_formula_labels` |
| A075 | `test_A075_text_reports_rows_sets_sample_note_and_disclaimer` |
| A076 | `test_A076_html_has_accessible_tables_bars_sets_and_disclaimer` |
| A077 | `test_A077_html_escapes_untrusted_text_and_has_no_script_or_external_assets` |
| A078 | `test_A078_empty_and_baseline_overload_rendering_distinguish_sets` |
| A079 | `test_A079_renderers_are_pure_deterministic_and_end_in_one_lf` |
| A080 | `test_A080_cli_output_is_utf8_and_lf_on_all_platforms` |
| A081 | `test_A081_imports_are_silent_and_input_strings_are_not_executed` |
| A082 | `test_A082_original_specification_and_fixture_hashes_are_unchanged` |
| A083 | `test_A083_all_bundled_models_pass_exact_and_sensitivity_accounting` |

Actual local results:

```text
python -m unittest discover -v
Ran 83 tests — OK

python -m compileall -q last_straw tests
Passed

git diff --cached --check
Passed
```

## Immutable inputs

All SHA-256 values match the original task package:

| File | SHA-256 |
|---|---|
| `docs/SPEC.md` | `ad43a527fe26c3180a4d1cdce21afea16a64f7a70780bc52480d11a1ffaa0137` |
| `docs/ACCEPTANCE.md` | `7428bdaee69d0daad40e31be5556290163a0ae173da8a14b21c2d98c4ead0f37` |
| `examples/server.json` | `5515272f7f54ae946af42a91180259805e6654601ddd3f65ce075e843acbe0ed` |
| `examples/time.json` | `ac324889bf5416fc5dc37a4a5b842ddb499119d1468df49f83e1c22685d3e75f` |
| `examples/budget.json` | `7b8d5a0e673966c5a65ef06489b92ccb97970575919490d8601b08dc0946f1e0` |
| `examples/control.json` | `cc608bbad54f0b1f02d930e2343cbc4b365ab9de8bb819e6b7f4e31e229073bb` |
| `examples/expected.json` | `05441307b307bbd08544b2c61c873b7ec28b72bc4d3f979362bb3b80f90f8fcf` |
| `examples/expected.csv` | `235a54d4e3a3f36edd718c22d0069628e9cf5efc5c5a80e009e6f7f38f6a3e9a` |

## GitHub Actions

The push-triggered CI run for commit `7d9a302` completed successfully:
[run 46884590441](https://github.com/Ian684/last-straw/actions/runs/46884590441).
All six jobs passed: Ubuntu, Windows, and macOS with Python 3.10 and 3.13.
The workflow runs the full unittest suite and `compileall` in every matrix
environment.

## Repository settings and remaining manual action

The repository description already matched the requested description before
this implementation. The ten requested topics were applied and verified.
Enabling automatic deletion of merged head branches was denied by the
repository integration with HTTP 403 (`Resource not accessible by
integration`); verification shows that setting remains disabled. No branch
was deleted. If desired, enable **Settings → General → Pull Requests →
Automatically delete head branches** in the repository settings.

The model remains intentionally limited to nonnegative additive inputs,
exact enumeration through 16 items, bounded sampling through 100 items, and
discrete capacity grids. Sampled pivotal shares are estimates under
hypothetical uniform orderings, not causal findings or real-world event
probabilities.
