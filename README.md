# Simulation Layer

Simulation Layer turns a real decision into a structured brief.

Decisions die from two failures: implicit assumptions you do not write down, and confidence you do not calibrate against reality. Simulation Layer asks for 2-4 candidate paths, the assumption behind each path, and what winning looks like. It ranks the paths under a declared scoring framework, surfaces which assumptions drive the answer, and recommends one real-world experiment to run next. Later, you record what actually happened so future decisions can be calibrated against reality.

It does **not** run live execution, mutate Directive Kernel state, or act as a hidden orchestrator.

## Five-minute path

```bash
python -m simulation_layer ask "Which path should we test next?" \
  --candidates "Path A:core assumption for A" "Path B:core assumption for B" \
  --output-dir out
```

Then read, in order:

1. `out/agent_decision_contract.json` — best first artifact for agents
2. `out/operator_brief.md` — best first artifact for humans
3. `out/risk_review.json` — drilldown only when needed
4. `out/mission_control_bundle.json` — full control-layer bundle

Run the recommended real-world validation step, then come back later and record observed outcomes through the calibration flow.

## Python agent path

```python
from simulation_layer.examples import simulate_decision

run = simulate_decision(
    decision_question="Which validation experiment should we run next?",
    candidates=[
        {"name": "Service Probe", "core_assumption": "Buyers will pay for a narrow manual offer."},
        {"name": "Tool Probe", "core_assumption": "Users will adopt a thin prototype."},
    ],
    success_criteria=["one credible demand signal"],
    constraints=["low operator load"],
)

run.to_run_dir("out")
print(run.recommended_next_step)
```

Sensitivity check:

```python
shifted = run.with_overrides({"service_probe_a1.confidence": 0.25})
```

Override keys may use `assumption_id`, `assumption_id.confidence`, `shared.assumption_id`, or `scenario_id.assumption_id`.

## Main CLI commands

- shortcut run: `python -m simulation_layer ask "question" --candidates "A:assumption" "B:assumption" --output-dir out`
- write minimal packet: `python -m simulation_layer write-example --output packet.json --mode minimal`
- write full packet: `python -m simulation_layer write-example --output packet_full.json --mode full`
- run packet: `python -m simulation_layer run --input packet.json --output-dir out --with-calibration`
- run with bounded external actor modeling: `python -m simulation_layer run --input packet.json --output-dir out --with-calibration --enable-external-actors`
- update calibration: `python -m simulation_layer update-calibration --records out/calibration_records.json --observed-outcomes observed_outcomes.json --output-dir out`
- report calibration: `python -m simulation_layer report-calibration --records out/updated_calibration_records.json --output-dir out`
- compare bundles: `python -m simulation_layer compare-bundles --bundles bundle_a.json bundle_b.json --output bundle_comparison.json`
- review decision change: `python -m simulation_layer review-decision-change --bundles bundle_a.json bundle_b.json --output decision_change_review.json`

## Core output artifacts

Per run, the main artifacts are:

- `packet.json`
- `simulation_result.json`
- `agent_decision_contract.json`
- `operator_brief.md`
- `operator_brief.json`
- `decision_summary.json`
- `risk_review.json`
- `run_lineage_index.json`
- `mission_control_bundle.json`
- `calibration_records.json` when run with `--with-calibration`

Calibration flow adds:

- `updated_calibration_records.json`
- `calibration_report.json`
- `calibration_follow_up.json`
- `counterfactual_replay_corpus.json` when enough run artifacts exist

## Current maturity

- bounded branch comparison: implemented
- role and environment pressure modeling: implemented
- deterministic shadow traces: implemented
- bounded external actor modeling: optional via `--enable-external-actors`
- actor response calibration: implemented
- Mission Control artifact bundle: implemented
- recursive/open-ended agent-society runtime: intentionally not implemented
- standalone frontend/UI: intentionally removed; this repo is CLI/artifact/agent-first

## MiroFish status

MiroFish is reference material only for now. A smoke test of the CLI fork on this Windows/Codex setup required local subprocess fixes and still failed to produce usable agents or a verdict from a compact seed. Do not integrate or improve MiroFish until a future smoke test produces useful structured artifacts.

See `docs/runbooks/MIROFISH_CLI_SMOKE_TEST_REPORT.md` for the current gate result.

## Adjacent systems

These are bounded adjacent systems and are not the default path:

- `world_runtime`
- `execution_integration`
- `learning_pipeline`

Use them only when the core decision brief already exists and the adjacent contract is explicitly needed.

## Architecture guardrails

- copied-state input only
- structured decision support output
- no live execution queue
- no hidden autonomy
- no Directive Kernel mutation
- no UI/Mission Control replacement inside this repo

## Reference docs

- [START_HERE.md](START_HERE.md)
- [AGENTS.md](AGENTS.md)
- [Simulation_Layer_Full_Vision.md](Simulation_Layer_Full_Vision.md)
- [AGENT_QUICKSTART.md](docs/runbooks/AGENT_QUICKSTART.md)
- [AGENT_CONTRACT.md](docs/architecture/AGENT_CONTRACT.md)
- [SIMULATION_LAYER_PRODUCT_BOUNDARY.md](docs/architecture/SIMULATION_LAYER_PRODUCT_BOUNDARY.md)
- [OPERATOR_RUNBOOK.md](docs/runbooks/OPERATOR_RUNBOOK.md)
- [PACKET_AUTHORING_GUIDE.md](docs/runbooks/PACKET_AUTHORING_GUIDE.md)
