# Simulation Layer Project Complete

## Completion Statement

Simulation Layer is complete as a bounded copied-state foresight product.

This repo now provides the full intended product line:

- explicit simulation packets
- deterministic scenario evaluation
- structured operator-facing decision outputs
- calibration against observed outcomes
- Mission Control-ready bundle, comparison, history, and review artifacts

## Core Commands

Primary operator path:

```powershell
python -m simulation_layer write-example --output example_packet.json
python -m simulation_layer run --input example_packet.json --output-dir out --with-calibration
```

Primary read order:

1. `out/decision_summary.json`
2. `out/risk_review.json`
3. `out/mission_control_bundle.json`

Calibration path:

```powershell
python -m simulation_layer update-calibration --records out/calibration_records.json --observed-outcomes observed_outcomes.json --output-dir out
python -m simulation_layer report-calibration --records out/updated_calibration_records.json --output-dir out
```

Cross-run path:

```powershell
python -m simulation_layer compare-bundles --bundles bundle_a.json bundle_b.json --output bundle_comparison.json
python -m simulation_layer build-bundle-history --bundles bundle_a.json bundle_b.json --output mission_control_history_view.json
python -m simulation_layer review-decision-change --bundles bundle_a.json bundle_b.json --output decision_change_review.json
```

## Artifact Map

Primary run artifacts:

- `simulation_result.json`
- `decision_summary.json`
- `risk_review.json`
- `mission_control_bundle.json`

Calibration artifacts:

- `calibration_records.json`
- `updated_calibration_records.json`
- `calibration_report.json`
- `calibration_follow_up.json`

Cross-run artifacts:

- `mission_control_history_view.json`
- `mission_control_bundle_comparison.json`
- `decision_change_review.json`

## Stable Boundaries

Simulation Layer is intentionally bounded to:

- copied-state input only
- deterministic scenario evaluation
- structured decision support output
- calibration/accountability against reality

It intentionally does not own:

- live execution
- Directive Kernel mutation
- workflow orchestration
- Mission Control frontend behavior
- open-ended agent-world runtime

## Verification Standard

The finished project should always be validated with:

```powershell
python -m simulation_layer write-schemas --output-dir artifacts/schemas
python -m simulation_layer write-goldens --output-dir artifacts/goldens
pytest -q
```

## Final Note

The project is complete in bounded form.

Future work, if any, should be treated as a new expansion phase rather than unfinished core product work.
