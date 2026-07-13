# Simulation Layer Operator Runbook

This runbook is the minimum correct flow for operating the current Simulation Layer.

If you only need the shortest safe path, do only these sections in order:

1. Generate a packet
2. Run simulation
3. Read `operator_brief.md` or `operator_brief.json`
4. Update calibration after real outcomes exist
5. Build a calibration report

## 1. Generate A Packet

Create an example packet:

```powershell
python -m simulation_layer write-example --output example_packet.json --mode minimal
```

If you want the richer full packet template:

```powershell
python -m simulation_layer write-example --output example_packet_full.json --mode full
```

If you want to exercise bounded external actor modeling:

```powershell
python -m simulation_layer write-example --output example_packet_with_actors.json --mode minimal --include-external-actors
```

Use the minimal packet for the shortest operator path.
Use the full packet when you need explicit role, environment, or richer copied-state detail from the start.

For a field-by-field guide, see:

- [PACKET_AUTHORING_GUIDE.md](/C:/Users/User/projects/simulation/docs/runbooks/PACKET_AUTHORING_GUIDE.md)
- [Examples Index](/C:/Users/User/projects/simulation/docs/examples/README.md)

## 2. Run Simulation

Run with calibration placeholders enabled:

```powershell
python -m simulation_layer run --input example_packet.json --output-dir out --with-calibration
```

Optional bounded external actor modeling:

```powershell
python -m simulation_layer run --input example_packet.json --output-dir out --with-calibration --enable-external-actors
```

Primary artifacts produced in out:

- simulation_result.json
- operator_brief.json
- operator_brief.md
- compact_report.json
- verbose_report.json
- decision_summary.json
- risk_review.json
- run_lineage_index.json
- mission_control_bundle.json
- calibration_records.json

## 3. Read Decision Outputs

Start in this order:

1. operator_brief.md
2. operator_brief.json
3. decision_summary.json
4. risk_review.json
5. mission_control_bundle.json

Interpretation checklist:

- favored scenario and confidence band
- one-sentence why the path wins
- top decision-driving assumptions
- branch watchpoints and fragile points
- strongest assumptions and missing information
- recommended next real-world validation step

## 4. Record Observed Outcomes

Prepare observed outcomes JSON based on real-world experiment results.
If the run used `--enable-external-actors`, include `actor_response_signals` in each observed outcome when you have real ecosystem or market reaction evidence.

Update calibration records:

```powershell
python -m simulation_layer update-calibration --records out/calibration_records.json --observed-outcomes observed_outcomes.json --output-dir out
```

This writes:

- updated_calibration_records.json
- calibration_summary.json
- counterfactual_replay_corpus.json, when the run directory also contains `packet.json` and `simulation_result.json`

The replay corpus compares the original favored path with observed outcome evidence. It is bounded hindsight analysis, not a new simulation run and not invented evidence for unobserved branches.

## 5. Build Calibration Report

```powershell
python -m simulation_layer report-calibration --records out/updated_calibration_records.json --output-dir out
```

This writes:

- calibration_report.json
- calibration_follow_up.json
- report_summary.json

Use these to identify recurring miss patterns and follow-up actions.
The calibration report will also surface external actor response match rates when those signals were provided.
Start with `calibration_follow_up.json` if you want the shortest operator-facing calibration read.
When external actors are enabled, the verbose and Mission Control artifacts also expose bounded actor-society interaction cycles and ecosystem volatility.

## 6. Build Mission Control Bundle From Run Directory

If needed, rebuild bundle from existing run artifacts:

```powershell
python -m simulation_layer bundle-run --run-dir out --packet example_packet.json --output out/mission_control_bundle.json
```

For Mission Control consumption, open `mission_control_bundle.json` at `primary_brief` first.
Use the bundle as the primary control-layer container.
Use `decision_summary.json` and `risk_review.json` only as supporting drilldowns.

## 7. Compare Runs

Compare two or more run bundles:

```powershell
python -m simulation_layer compare-bundles --bundles bundle_a.json bundle_b.json --output bundle_comparison.json
```

Optional baseline selection:

```powershell
python -m simulation_layer compare-bundles --bundles bundle_a.json bundle_b.json --baseline-simulation-id sim_branch_compare_2026_04_21 --output bundle_comparison.json
```

The CLI also writes `bundle_comparison_manifest.json` beside the comparison output. Use it to trace:

- input bundle paths
- bundle count
- baseline selection
- generated comparison output path
- top-level comparison summary

For operator reading, start with the comparison artifact's brief carry-through first:

- `baseline_primary_brief`
- `latest_primary_brief`

Then inspect raw deltas only if needed.

## 8. Build Decision Change Review

Build an operator-priority review from bundles:

```powershell
python -m simulation_layer review-decision-change --bundles bundle_a.json bundle_b.json --baseline-simulation-id sim_branch_compare_2026_04_21 --output decision_change_review.json
```

If you want an explicit policy artifact attached to the review:

```powershell
python -m simulation_layer write-decision-review-policy --output configs/decision_review_policy.json
python -m simulation_layer review-decision-change --bundles bundle_a.json bundle_b.json --baseline-simulation-id sim_branch_compare_2026_04_21 --policy-config configs/decision_review_policy.json --output decision_change_review.json
```

The resulting `decision_change_review.json` includes:

- `policy_reference.policy_id`
- `policy_reference.policy_version`
- `policy_reference.source_kind`
- `policy_reference.source_ref`

The CLI also writes `decision_review_manifest.json` beside the review output. Use it to trace:

- input bundle paths
- baseline selection
- policy reference
- generated output paths
- top-level review summary

For operator reading, start with:

- `latest_primary_brief`
- `operator_posture`
- `review_focus`

## 9. Build Cross-Run History

Create or gather run lineage index files, then build run history:

```powershell
python -m simulation_layer build-history --indexes run_a_index.json run_b_index.json --output run_history_view.json
```

For the Mission Control bundle path, build history directly from bundle artifacts:

```powershell
python -m simulation_layer build-bundle-history --bundles bundle_a.json bundle_b.json --output mission_control_history_view.json
```

The CLI also writes `bundle_history_manifest.json` beside the Mission Control history output. Use it to trace:

- input bundle paths
- bundle count
- generated history output path
- top-level history summary

For operator reading, start with:

- `latest_primary_brief`
- `latest_decision_snapshot`
- `confidence_summary`

## 10. Build Calibration Learning History

If you have multiple calibration reports from separate runs, aggregate them into one learning-history view:

```powershell
python -m simulation_layer build-calibration-history --reports report_a.json report_b.json --output calibration_history_view.json
```

Use this artifact to inspect:

- readiness trend across runs
- score and evidence error direction
- actor-response alignment trend
- recurring learning priorities across the accumulated calibration corpus

If you are running a real-use validation cycle, pair this with:

- [CALIBRATION_PILOT_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/CALIBRATION_PILOT_RUNBOOK.md)
- [example_calibration_pilot_scorecard.json](/C:/Users/User/projects/simulation/artifacts/goldens/example_calibration_pilot_scorecard.json)

## 11. Refresh Contract Artifacts

When implementation changes contracts or reports, regenerate schemas and goldens:

```powershell
python -m simulation_layer write-schemas --output-dir artifacts/schemas
python -m simulation_layer write-goldens --output-dir artifacts/goldens
```

## 12. Validate

Run test suite:

```powershell
pytest -q
```

Expected: all tests pass before publishing artifacts.

## 13. Use Adjacent Systems

The bounded adjacent systems now support a clearer operator path:

World runtime preparation and run:

```powershell
python -m world_runtime prepare-run --bundle out/mission_control_bundle.json --output-dir runtime_out
python -m world_runtime run --seed runtime_out/world_runtime_seed_packet.json --output-dir runtime_out
```

Key outputs:

- world_runtime_preparation.json
- world_runtime_seed_packet.json
- world_runtime_summary.json
- world_runtime_report.json
- world_runtime_run_state.json

Execution handoff and explicit reviewed outcome:

```powershell
python -m execution_integration propose-execution --bundle out/mission_control_bundle.json --approved-by operator --approval-reason "Approved." --destination-system directive_kernel --output execution_proposal.json
python -m execution_integration record-outcome --proposal execution_proposal.json --output-dir execution_out --realized-score 6.8 --evidence-strength 0.71
```

Key outputs:

- execution_proposal.json
- execution_run_state.json
- execution_outcome_handoff.json
- observed_outcome_seed.json

Learning proposal with replay support:

```powershell
python -m learning_pipeline propose-learning-update --calibration-history artifacts/goldens/example_calibration_history_view.json --scoring-config configs/default_branch_scoring_config.json --decision-review-policy configs/default_decision_review_policy.json --counterfactual-replay artifacts/goldens/example_counterfactual_replay_corpus.json --output-dir learning_out
```

Key outputs:

- learning_update_proposal.json
- scoring_config_patch.json
- decision_review_policy_patch.json
- learning_run_state.json

Use the counterfactual replay corpus when you want learning proposals to consider cross-run favored-path reversals explicitly, not just accumulated calibration metrics.

## Safety Boundaries

Always preserve these boundaries:

- copied-state only
- no live execution
- no kernel mutation
- no hidden autonomy
- simulation informs decisions; it does not become authority
