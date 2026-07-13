# Agent Quickstart

This is the shortest safe path for Hermes/Codex-style agents using Simulation Layer.

## Rule of thumb

Use Simulation Layer when you need a structured second pass on a decision before real commitment.

Do **not** use it as:

- a live executor
- a task queue
- a Directive Kernel mutator
- a prediction oracle
- a UI project

## Fastest CLI path

```bash
python -m simulation_layer ask "Which path should we test next?" \
  --candidates "Path A:core assumption for A" "Path B:core assumption for B" \
  --output-dir out
```

Read in this order:

1. `out/agent_decision_contract.json`
2. `out/operator_brief.md`
3. `out/risk_review.json` only if the recommendation is fragile
4. `out/mission_control_bundle.json` only if deeper provenance is needed

## Fastest Python path

```python
from simulation_layer.examples import simulate_decision

run = simulate_decision(
    decision_question="Which path should we test next?",
    candidates=[
        ("Path A", "core assumption for A"),
        ("Path B", "core assumption for B"),
    ],
)
run.to_run_dir("out")
```

Then read `out/agent_decision_contract.json` first.

## Sensitivity check

Use this when the decision hinges on one assumption:

```python
shifted = run.with_overrides({"assumption_id.confidence": 0.25})
```

If the recommendation flips, tell the operator the decision is fragile and name the assumption that needs validation.

## Calibration path

After real-world evidence exists:

```bash
python -m simulation_layer update-calibration \
  --records out/calibration_records.json \
  --observed-outcomes observed_outcomes.json \
  --output-dir out

python -m simulation_layer report-calibration \
  --records out/updated_calibration_records.json \
  --output-dir out
```

Read:

1. `out/calibration_follow_up.json`
2. `out/calibration_report.json`
3. `out/counterfactual_replay_corpus.json` if present

## MiroFish gate

Do not integrate MiroFish by default. See:

- `docs/runbooks/MIROFISH_CLI_SMOKE_TEST_REPORT.md`

Current gate result: failed. Treat MiroFish as reference material only until a future smoke test produces useful structured artifacts.

Optional CAMEL/OASIS second-opinion adapter:

- `docs/runbooks/CAMEL_OASIS_SMOKE_TEST_REPORT.md`
- `docs/runbooks/OASIS_SECOND_OPINION_ADAPTER.md`
- `docs/runbooks/OASIS_REAL_DECISION_GATE_REPORT.md`

Current gate result: passed as an external opt-in artifact generator on 3 real decision contracts. Do not wire into default `run`/`ask` until a comparison artifact proves repeated operator value. Use `--max-tokens 1400` for full `agent_decision_contract.json` inputs.

## Agent output template

When reporting a Simulation Layer result back to the operator, keep it short:

```text
Verdict: <recommended path> (<confidence tier>)
Why: <one sentence from agent_decision_contract/operator_brief>
Fragile assumption: <top assumption or blocker>
Next validation: <recommended next real-world step>
Artifacts: out/agent_decision_contract.json, out/operator_brief.md
```

## Stop lines

Stop and ask before doing any of these:

- changing scoring heuristics to make one answer look better
- adding a UI/frontend back
- wiring live execution
- mutating Directive Kernel state
- integrating MiroFish despite the failed smoke gate
