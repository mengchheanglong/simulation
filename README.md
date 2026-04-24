# Simulation Layer

Simulation Layer is a copied-state shadow decision system for Transcendiverse.

It evaluates bounded candidate futures and returns structured, operator-usable decision support artifacts.

It does not run live execution.
It does not mutate Directive Kernel state.

If you want the fastest correct entrypoint, start with [START_HERE.md](/C:/Users/User/projects/simulation/START_HERE.md).

## Current Maturity

- v0 branch comparison: complete
- v1 role and environment modeling: complete
- deterministic shadow execution traces: implemented
- bounded per-phase divergence branches: implemented (`early_signal`, `assumption_failure`)
- adaptive phase propagation across later steps: implemented in bounded deterministic form
- bounded v2 external actor modeling: implemented behind `--enable-external-actors`
- bounded copied-state actor-society interaction runtime: implemented
- bounded actor-response calibration against observed outcomes: implemented
- Mission Control artifact surface: implemented
- recursive/open-ended agent-society runtime: intentionally not implemented

## What The System Does Today

- accepts explicit simulation packets with goal, copied kernel snapshot, scenarios, assumptions, and scoring framework
- evaluates bounded scenarios with deterministic scoring and comparison
- models copied-state role interaction pressure and copied-state environment pressure
- emits uncertainty ranges and projected signal windows
- generates shadow execution traces with bounded branch outcomes and adaptation carryover
- can optionally model copied-state external actors, projected responses, bounded actor-society interaction cycles, and response-aware propagation in bounded mode
- recommends one next real-world validation step
- supports calibration update and calibration reporting flow, including external actor response signals
- packages Mission Control-friendly artifacts and cross-run bundle comparisons

## Primary Run Path

Start here if you only need the minimum correct operator flow:

1. Write an example packet:

```powershell
python -m simulation_layer write-example --output example_packet.json --mode minimal
```

Rich packet template:

```powershell
python -m simulation_layer write-example --output example_packet_full.json --mode full
```

Optional external actor packet:

```powershell
python -m simulation_layer write-example --output example_packet_with_actors.json --mode minimal --include-external-actors
```

2. Run simulation and write result artifacts:

```powershell
python -m simulation_layer run --input example_packet.json --output-dir out --with-calibration
```

3. Read first:

- out/operator_brief.md
- out/operator_brief.json

Then drill down only if needed:

- out/decision_summary.json
- out/risk_review.json
- out/mission_control_bundle.json

This is the smallest recommended product path.
Use comparison, history, and review commands only after you already have multiple completed runs.

## Standalone Frontend

The repo now includes a local standalone frontend for the same canonical operator path.
It is a thin UI over existing packets, CLI-backed runs, and generated artifacts.
The frontend uses Vue 3 + Vite, matching the framework family used by the MiroFish reference, while keeping Simulation Layer-specific decision-support boundaries.

Development mode:

```powershell
python -m frontend_adapter --host 127.0.0.1 --port 8765
cd frontend
npm install
npm run dev
```

Then open `http://127.0.0.1:3000`.

Adapter-served mode:

```powershell
cd frontend
npm install
npm run build
cd ..
python -m frontend_adapter --host 127.0.0.1 --port 8765
```

Then open `http://127.0.0.1:8765`.

Use the frontend in this order:

1. `New Run`
2. guided minimal packet
3. run status
4. `Brief`
5. optional `Analysis`, `Calibration`, `Bundle`, and `History`

Frontend runbook:

- [FRONTEND_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/FRONTEND_RUNBOOK.md)

For Mission Control-facing consumption, treat these as the primary control-layer surfaces:

- `mission_control_bundle.json` and its top-level `primary_brief`
- `mission_control_history_view.json`
- `mission_control_bundle_comparison.json`
- `decision_change_review.json`

Treat `decision_summary.json` and `risk_review.json` as drilldowns, not as equal-status entrypoints.

If you are authoring a real packet for the first time, use the packet authoring guide:

- [PACKET_AUTHORING_GUIDE.md](/C:/Users/User/projects/simulation/docs/runbooks/PACKET_AUTHORING_GUIDE.md)
- [Examples Index](/C:/Users/User/projects/simulation/docs/examples/README.md)

## Main CLI Commands

- run simulation: `python -m simulation_layer run --input packet.json --output-dir out --with-calibration`
- run simulation with bounded external actor modeling: `python -m simulation_layer run --input packet.json --output-dir out --with-calibration --enable-external-actors`
- write schemas: `python -m simulation_layer write-schemas --output-dir artifacts/schemas`
- write golden fixtures: `python -m simulation_layer write-goldens --output-dir artifacts/goldens`
- update calibration: `python -m simulation_layer update-calibration --records out/calibration_records.json --observed-outcomes observed_outcomes.json --output-dir out`
- report calibration: `python -m simulation_layer report-calibration --records out/updated_calibration_records.json --output-dir out`
- index a run: `python -m simulation_layer index-run --packet packet.json --result out/simulation_result.json --output out/run_lineage_index.json`
- build run history: `python -m simulation_layer build-history --indexes run_a.json run_b.json --output run_history.json`
- build bundle from run dir: `python -m simulation_layer bundle-run --run-dir out --packet packet.json --output out/mission_control_bundle.json`
- compare bundles: `python -m simulation_layer compare-bundles --bundles bundle_a.json bundle_b.json --output bundle_comparison.json`

## Core Output Artifacts

Per run, the main artifacts are:

- simulation_result.json
- operator_brief.json
- operator_brief.md
- agent_decision_contract.json
- compact_report.json
- verbose_report.json
- decision_summary.json
- risk_review.json
- run_lineage_index.json
- mission_control_bundle.json
- calibration_records.json (when run with `--with-calibration`)

Calibration flow adds:

- updated_calibration_records.json
- calibration_report.json
- calibration_follow_up.json

Observed outcomes may also include `actor_response_signals` so calibration can compare predicted external responses against reality.

Cross-run support adds:

- run_history_view.json
- mission_control_bundle_comparison.json
- calibration_history_view.json
- counterfactual_replay_corpus.json

Calibration learning accumulation:

- `python -m simulation_layer build-calibration-history --reports report_a.json report_b.json --output calibration_history_view.json`

Derived helper artifacts also exist:

- summary.json
- report_summary.json
- bundle_comparison_manifest.json
- bundle_history_manifest.json
- decision_review_manifest.json

## Adjacent Systems

The repo also includes bounded adjacent systems that stay outside the core Simulation Layer boundary:

- `world_runtime`
  - `python -m world_runtime prepare-run --bundle mission_control_bundle.json --output-dir out`
  - `python -m world_runtime run --seed out/world_runtime_seed_packet.json --output-dir out`
- `execution_integration`
  - `python -m execution_integration propose-execution --bundle mission_control_bundle.json --approved-by operator --approval-reason "Approved." --destination-system directive_kernel --output execution_proposal.json`
  - `python -m execution_integration record-outcome --proposal execution_proposal.json --output-dir out --realized-score 6.8 --evidence-strength 0.71`
- `learning_pipeline`
  - `python -m learning_pipeline propose-learning-update --calibration-history artifacts/goldens/example_calibration_history_view.json --scoring-config configs/default_branch_scoring_config.json --decision-review-policy configs/default_decision_review_policy.json --counterfactual-replay artifacts/goldens/example_counterfactual_replay_corpus.json --output-dir out`

These adjacent systems now also emit compact run-state artifacts for operational traceability.

## Release Surface Freeze

The stable release surfaces for the finished bounded product are:

- simulation_result.json
- operator_brief.json
- decision_summary.json
- risk_review.json
- mission_control_bundle.json
- mission_control_history_view.json
- mission_control_bundle_comparison.json
- decision_change_review.json
- calibration_report.json
- calibration_follow_up.json

Compatibility or convenience artifacts such as `summary.json`, `report_summary.json`, and the manifest files are derived helpers, not the main contract boundary.

## Stable Product Boundary

The stable product boundary is documented in [SIMULATION_LAYER_PRODUCT_BOUNDARY.md](/C:/Users/User/projects/simulation/docs/architecture/SIMULATION_LAYER_PRODUCT_BOUNDARY.md).
The canonical agent workflow is documented in [AGENT_CONTRACT.md](/C:/Users/User/projects/simulation/docs/architecture/AGENT_CONTRACT.md).

Final finish status is documented in [SIMULATION_LAYER_FINAL_STATUS.md](/C:/Users/User/projects/simulation/docs/architecture/SIMULATION_LAYER_FINAL_STATUS.md).

Project close-out is documented in [SIMULATION_LAYER_PROJECT_COMPLETE.md](/C:/Users/User/projects/simulation/docs/architecture/SIMULATION_LAYER_PROJECT_COMPLETE.md).

Operator usage walkthrough is documented in [OPERATOR_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/OPERATOR_RUNBOOK.md).

Packet creation guidance is documented in [PACKET_AUTHORING_GUIDE.md](/C:/Users/User/projects/simulation/docs/runbooks/PACKET_AUTHORING_GUIDE.md).
Real-use pilot guidance is documented in [CALIBRATION_PILOT_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/CALIBRATION_PILOT_RUNBOOK.md).

## Primary Agent Path

If you are consuming the system as a coding agent, use this order:

1. generate a minimal packet
2. run simulation
3. read `out/agent_decision_contract.json`
4. open `out/mission_control_bundle.json` only if you need deeper drilldown
5. later update calibration and read `calibration_report.json`

## Architecture Guardrails

- copied-state in, structured decision support out
- no live execution queue
- no hidden autonomy
- no Directive Kernel mutation
- no Mission Control frontend replacement

## Reference Docs

- [START_HERE.md](START_HERE.md)
- [AGENTS.md](AGENTS.md)
- [Simulation_Layer_Full_Vision.md](Simulation_Layer_Full_Vision.md)
- [SIMULATION_LAYER_PRODUCT_BOUNDARY.md](/C:/Users/User/projects/simulation/docs/architecture/SIMULATION_LAYER_PRODUCT_BOUNDARY.md)
- [OPERATOR_RUNBOOK.md](/C:/Users/User/projects/simulation/docs/runbooks/OPERATOR_RUNBOOK.md)
