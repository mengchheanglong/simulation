# Real-Use Calibration Pilot Runbook

This runbook defines the recommended first real-use pilot for the finished bounded Simulation Layer.

The goal is not to prove perfect prediction.
The goal is to prove that the system improves decision clarity, produces useful next validation steps, and creates a better calibration loop than ad hoc decision-making.

## Pilot Scope

Use a narrow pilot:

- `8` to `12` real decisions
- over `4` to `8` weeks
- in one decision domain

Good pilot domains:

- which path to test next
- which narrow offer to validate next
- which workflow or prototype slice to test next
- which assumption deserves the next evidence loop

Avoid mixing many unrelated decision classes in the first pilot.

## Default Pilot Flow

For each decision:

1. write a minimal packet
2. run simulation
3. read `operator_brief.md`
4. choose the real next validation step
5. after real evidence exists, record observed outcomes
6. build a calibration report

Use these commands:

```powershell
python -m simulation_layer write-example --output packet.json --mode minimal
python -m simulation_layer run --input packet.json --output-dir out --with-calibration
python -m simulation_layer update-calibration --records out/calibration_records.json --observed-outcomes observed_outcomes.json --output-dir out
python -m simulation_layer report-calibration --records out/updated_calibration_records.json --output-dir out
```

## Packet Authoring Rules

Keep pilot packets simple:

- use `2` to `4` scenarios
- keep the time horizon short and concrete
- make assumptions explicit
- prefer the minimal packet unless the simpler packet is clearly insufficient

Use the full packet only when you truly need:

- role projections
- environment factors
- explicit external actors

## Outcome Recording Rules

For each decision, record:

- whether the recommended path was used
- whether the recommended validation step was actually run
- realized score
- evidence strength
- observed upside
- observed downside
- external actor response signals when relevant

Do not leave pilot decisions half-recorded if the real-world test has completed.

## Review Cadence

Recommended cadence:

- weekly quick review of new runs
- biweekly calibration review
- end-of-pilot review using the scorecard

Use:

- `operator_brief.json`
- `calibration_report.json`
- `calibration_follow_up.json`
- `decision_change_review.json`
- `calibration_history_view.json`

## Success Criteria

Treat the pilot as successful if most of these are true:

- completed run rate is at least `0.8`
- operator clarity improved rate is at least `0.65`
- recommended validation step usage rate is at least `0.6`
- the team can name the next bottleneck clearly

Do not define success as perfect forecast accuracy.

## Pilot Scorecard

Use the checked-in example scorecard as the template:

- [example_calibration_pilot_scorecard.json](/C:/Users/User/projects/simulation/artifacts/goldens/example_calibration_pilot_scorecard.json)

It should be updated manually during the pilot.

The scorecard is designed to answer:

- did the team actually complete enough runs
- did the operator brief improve clarity
- did the recommended next validation step get used
- what is the next bottleneck:
  - `packet_authoring`
  - `brief_clarity`
  - `provenance`
  - `calibration_interpretation`

## How To Choose The Next Bottleneck

Use this rule:

- if packets are slow or inconsistent to create, choose `packet_authoring`
- if operators do not understand the answer quickly, choose `brief_clarity`
- if users mistrust why the answer was produced, choose `provenance`
- if calibration outputs are hard to interpret, choose `calibration_interpretation`

Do not respond to a weak pilot by adding more simulation depth automatically.

## Related Artifacts

- [example_calibration_history_view.json](/C:/Users/User/projects/simulation/artifacts/goldens/example_calibration_history_view.json)
- [example_decision_change_review.json](/C:/Users/User/projects/simulation/artifacts/goldens/example_decision_change_review.json)
- [example_calibration_pilot_scorecard.json](/C:/Users/User/projects/simulation/artifacts/goldens/example_calibration_pilot_scorecard.json)

## Related Docs

- [PACKET_AUTHORING_GUIDE.md](/C:/Users/User/projects/simulation/docs/runbooks/PACKET_AUTHORING_GUIDE.md)
- [OPERATOR_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/OPERATOR_RUNBOOK.md)
- [AGENT_CONTRACT.md](/C:/Users/User/projects/simulation/docs/architecture/AGENT_CONTRACT.md)
