# Start Here

This repo is already complete for its intended bounded scope.

The question is not "what feature is missing?"
The question is "what is the fastest correct path to use it well?"

Simulation Layer is a copied-state decision review tool.

It helps you answer:

- which path should we test next?
- why does that path look strongest?
- what assumptions are driving the answer?
- what should we validate in reality next?

It does **not**:

- execute live work
- mutate Directive Kernel state
- act as a hidden orchestrator

## Fastest Operator Path

If you are using the system as a human operator, do this:

1. Write a minimal packet:

```powershell
python -m simulation_layer write-example --output packet.json --mode minimal
```

2. Run the simulation:

```powershell
python -m simulation_layer run --input packet.json --output-dir out --with-calibration
```

3. Open first:

- `out/operator_brief.md`
- `out/operator_brief.json`

4. Only drill down if needed:

- `out/decision_summary.json`
- `out/risk_review.json`
- `out/mission_control_bundle.json`

Operator docs:

- [README.md](/C:/Users/User/projects/simulation/README.md)
- [OPERATOR_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/OPERATOR_RUNBOOK.md)
- [PACKET_AUTHORING_GUIDE.md](/C:/Users/User/projects/simulation/docs/runbooks/PACKET_AUTHORING_GUIDE.md)
- [CALIBRATION_PILOT_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/CALIBRATION_PILOT_RUNBOOK.md)

## Fastest Agent Path

If you are using the repo as an AI coding agent, do this:

1. Generate or refine a minimal packet
2. Run the simulation
3. Read `out/agent_decision_contract.json` first
4. Open `out/mission_control_bundle.json` only if you need deeper context
5. When real outcomes exist, update calibration and read `calibration_report.json`

Primary command:

```powershell
python -m simulation_layer run --input packet.json --output-dir out --with-calibration
```

To test what would change the recommendation in Python:

```python
shifted = run.with_overrides({"assumption_id.confidence": 0.25})
```

Agent docs:

- [AGENTS.md](/C:/Users/User/projects/simulation/AGENTS.md)
- [AGENT_CONTRACT.md](/C:/Users/User/projects/simulation/docs/architecture/AGENT_CONTRACT.md)
- [SIMULATION_LAYER_PRODUCT_BOUNDARY.md](/C:/Users/User/projects/simulation/docs/architecture/SIMULATION_LAYER_PRODUCT_BOUNDARY.md)
- [MIROFISH_CLI_SMOKE_TEST_REPORT.md](/C:/Users/User/projects/simulation/docs/runbooks/MIROFISH_CLI_SMOKE_TEST_REPORT.md)

## Canonical Primary Outputs

Human-facing first:

- `operator_brief.json`
- `operator_brief.md`

Machine-facing first:

- `agent_decision_contract.json`

Mission Control first:

- `mission_control_bundle.json`
- `mission_control_history_view.json`
- `mission_control_bundle_comparison.json`
- `decision_change_review.json`

## If You Need Examples

- [Examples Index](/C:/Users/User/projects/simulation/docs/examples/README.md)
- [docs/README.md](/C:/Users/User/projects/simulation/docs/README.md)

## Boundary Reminder

Keep the product identity intact:

- copied-state input only
- deterministic bounded evaluation
- structured decision-support output
- no live execution
- no hidden autonomy
- no Directive Kernel mutation
