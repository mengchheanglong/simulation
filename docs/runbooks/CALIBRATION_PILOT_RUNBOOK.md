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

When `out/packet.json` and `out/simulation_result.json` are present, `update-calibration` also writes:

- `counterfactual_replay_corpus.json`

This replay corpus compares the original favored path with observed outcome evidence. It does not invent outcomes for unobserved branches and does not change scoring semantics.

## Packet Authoring Rules

Keep pilot packets simple:

- use `2` to `4` scenarios
- keep the time horizon short and concrete
- make assumptions explicit
- prefer the minimal packet unless the simpler packet is clearly insufficient
- prefer templates in [PILOT_PACKET_TEMPLATES.md](./PILOT_PACKET_TEMPLATES.md) for recurring decision shapes

Fast path:

```powershell
python -m simulation_layer ask "Which path should we test next?" `
  --candidates "A:<assumption>" "B:<assumption>" `
  --output-dir runs/pilot_YYYYmmdd_slug `
  --framework lean_validation
```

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

### Outcome close-out checklist (use every time)

At decision time (same day as the run):

- [ ] Run dir written under `runs/pilot_...`
- [ ] Entry added to `CALIBRATION_PILOT_LOG.md`
- [ ] Outcome stub filled: check date, chosen real action, what evidence will count
- [ ] Calendar reminder set for the 30-day check date (title: `SL pilot outcome: <decision id>`)

On the check date (or within 3 days):

- [ ] Write `observed_outcomes.json` in the run dir
- [ ] Run `update-calibration` then `report-calibration`
- [ ] Confirm `counterfactual_replay_corpus.json` exists when packet + result are present
- [ ] Update the pilot log Observed Result section
- [ ] Note recommendation-followed: `yes` / `partial` / `no`

### Overdue definition

A decision is **overdue** when:

- `Observed outcome recorded` is still `false`, and
- today is more than **3 days after** the logged 30-day outcome check date

When overdue, close it before authoring new engine work.

### Pilot tracking helper (optional, pilot-only)

Each pilot run may include `pilot_tracking.json`:

```json
{
  "schema_version": "sim.pilot.tracking.1",
  "decision_id": "007",
  "simulation_id": "sim_...",
  "outcome_due_at": "2026-08-13T23:59:59+00:00",
  "outcome_recorded": false,
  "grace_days": 3
}
```

List status:

```powershell
python scripts/list_pilot_overdue.py
```

This helper is outside the core Simulation Layer engine and does not change packet/result schemas.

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
- `counterfactual_replay_corpus.json`
- `CALIBRATION_PILOT_LOG.md`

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
