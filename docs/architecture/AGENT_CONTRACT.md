# Agent Contract

This document defines the canonical AI-agent workflow for the bounded Simulation Layer repo.

## Purpose

Agents should use this repo to improve decision clarity before real commitment.

They should not treat it as:

- a live execution engine
- a Directive Kernel replacement
- a hidden orchestrator

## Canonical Agent Workflow

1. author or refine a packet from the minimal template
2. run simulation
3. read `agent_decision_contract.json` first
4. open `mission_control_bundle.json` only for deeper drilldown
5. once real outcomes exist, update calibration
6. read `calibration_report.json` or `calibration_follow_up.json`
7. for multiple runs, use `decision_change_review.json`

## Primary Commands

Minimal packet:

```powershell
python -m simulation_layer write-example --output packet.json --mode minimal
```

Run:

```powershell
python -m simulation_layer run --input packet.json --output-dir out --with-calibration
```

Calibration update:

```powershell
python -m simulation_layer update-calibration --records out/calibration_records.json --observed-outcomes observed_outcomes.json --output-dir out
```

Calibration report:

```powershell
python -m simulation_layer report-calibration --records out/updated_calibration_records.json --output-dir out
```

Cross-run review:

```powershell
python -m simulation_layer review-decision-change --bundles bundle_a.json bundle_b.json --output decision_change_review.json
```

## Primary Machine-Facing Artifact

The canonical machine-facing decision artifact is:

- `agent_decision_contract.json`

Read this first.

It is a bounded summary of:

- decision question
- recommended path
- confidence
- key reasons
- top assumptions
- decision blockers
- missing information
- recommended next action
- stable refs to the deeper artifacts

## Sensitivity Checks

Use the one-call result object's `with_overrides(...)` method when you need to answer "what would change the ranking?"

```python
from simulation_layer.examples import simulate_decision

run = simulate_decision(
    decision_question="Which path should we test?",
    candidates=[
        {"name": "Service Probe", "core_assumption": "Buyers will pay for the narrow offer."},
        {"name": "Tool Probe", "core_assumption": "Users will adopt a thin prototype."},
    ],
)
shifted = run.with_overrides({"a_1_service_probe.confidence": 0.25})
```

Override keys may use `assumption_id`, `assumption_id.confidence`, `shared.assumption_id`, or `scenario_id.assumption_id`.
The method re-runs the existing deterministic engine against a copied packet and returns another typed result object.

## Secondary Stable Artifacts

Agents may then read:

- `operator_brief.json`
- `decision_summary.json`
- `risk_review.json`
- `mission_control_bundle.json`
- `calibration_report.json`
- `calibration_follow_up.json`
- `decision_change_review.json`

## Canonical Imports For Repo Work

When editing code in this repo, prefer canonical subpackages:

- `simulation_layer.contracts`
- `simulation_layer.modeling.*`
- `simulation_layer.scoring.*`
- `simulation_layer.outputs.*`
- `simulation_layer.io.*`
- `simulation_layer.examples.*`
- `simulation_layer.calibration.*`

Do not reintroduce flat legacy import habits.

## What Agents Should Not Touch By Default

Do not default to changing:

- scoring heuristics to solve a UX problem
- adjacent packages when the problem is in the core operator or agent path
- `references/oasis` or `references/MiroFish`
- MiroFish CLI integration unless `docs/runbooks/MIROFISH_CLI_SMOKE_TEST_REPORT.md` has been superseded by a passing smoke test
- schemas or goldens unless the real contract changed
- world-runtime, execution-integration, or learning-pipeline behavior when the issue is default-path clarity

## No-Go Zones

Agents must not:

- add live execution
- mutate Directive Kernel state
- widen autonomy
- merge adjacent packages into the core Simulation Layer
- treat Mission Control as a second decision engine

## Success Condition

The agent path is working correctly when an agent can:

1. generate a minimal packet
2. run the simulation
3. read `agent_decision_contract.json`
4. identify the next validation step without reverse-engineering the repo
