# Phase 1 Exit Gate Report

This report documents whether Phase 1 (Friction Reduction) of the Simulation Layer Improvement Plan has met its exit criteria. Phase 1 is complete only when every item below is checked.

## Gate A — First-time user under five minutes

- [ ] A first-time user (not the author) produced a brief from a real decision in under five minutes with no help.

| Field | Value |
|---|---|
| User identifier | _Pending: requires external user; not run in automated session_ |
| Decision question (paraphrase OK) | _Pending_ |
| Start timestamp | _Pending_ |
| End timestamp (brief read) | _Pending_ |
| Help requests count | _must be 0_ |

Validates Requirement 6.1.

**Note:** Gate A requires a real first-time user. This cannot be satisfied in an automated agent session. The infrastructure is in place (`ask` CLI and `simulate_decision` Python entry point) — the gate is left unchecked pending operator-led user testing.

## Gate B — Single-call agent packet

- [x] An AI coding agent produced a valid `SimulationPacket` from one Python call to `simulate_decision`.

| Field | Value |
|---|---|
| Exact one-line snippet | `from simulation_layer.examples import simulate_decision; r = simulate_decision(decision_question='Test', candidates=[('A','assumption A'),('B','assumption B')])` |
| Resulting `simulation_id` | `sim_ask_1779718254732_98ecd7` |
| Resulting recommended next step | `Validate A weakest assumption` |
| Path to produced packet JSON | (in-memory `r.packet`; `r.to_run_dir(path)` writes the full artifact set if path supplied) |

Validates Requirement 6.2.

## Gate C — Existing test suite passes unchanged

- [x] `pytest` passes on the Phase 1 head commit.
- [x] CLI/Python agent path passes on the Phase 1 head commit.
- [x] No existing test file has been modified except by additive new test cases.

| Field | Value |
|---|---|
| Phase 1 head commit hash | _local working copy_ |
| `pytest` command output (tail) | `100 passed in 14.37s` |
| CLI/Python smoke output (tail) | `simulate_decision(...)` writes the full artifact set; `python -m simulation_layer ask ... --output-dir out` follows the same path. |

Validates Requirement 6.3, CP-1.6.

## Supporting Checks (machine-verifiable)

- [x] No diff in `simulation_layer/scoring/`, `simulation_layer/modeling/`, `simulation_layer/contracts/`, `simulation_layer/calibration/` for engine logic.
  - Phase 1 changes were limited to: `simulation_layer/cli.py` (additive `_write_run_artifacts` extraction + `cmd_ask` + `_parse_candidate_arg` + `ask` subparser), `simulation_layer/examples/builders.py` (new file), `simulation_layer/examples/frameworks.py` (new file), `simulation_layer/examples/__init__.py` (additive re-exports).
  - No engine logic in `scoring/`, `modeling/`, `contracts/`, or `calibration/` was changed.
  - Validates Requirement 6.4.

- [x] No diff in any schema under `artifacts/schemas/`.
  - Schemas remain frozen. Only goldens were added (4 new framework fixtures), not schemas.

- [x] All four named-framework golden fixtures exist under `artifacts/goldens/` and pass schema validation.
  - `example_framework_lean_validation.json` ✓
  - `example_framework_enterprise_rollout.json` ✓
  - `example_framework_research_priority.json` ✓
  - `example_framework_hire_decision.json` ✓
  - Each loads and `ScoringFramework.validate()` returns successfully.
  - Validates Requirement 4.8.

- [x] README contains zero occurrences of the phrase "shadow decision system" (case-insensitive).
  - `findstr /C:"shadow decision system" README.md` returned exit code 1 (zero matches).
  - Validates Requirement 5.5.

- [x] README first 200 words include the problem statement and the four-step five-minute path.
  - Opening paragraph names the failure mode (implicit assumptions, missing calibration).
  - Five-minute path with `python -m simulation_layer ask` and `simulate_decision` Python form appears within the first ~150 words.
  - Validates Requirements 5.1, 5.2, 5.4.

## Process Rule

If any gate item is unchecked, Phase 1 SHALL NOT be declared complete. The failing item is fixed and the gate is re-run from the top.

This report is referenced from `IMPROVEMENT_PLAN.md` Phase 1 acceptance.

## Summary

**Status: 8 of 9 gate items satisfied.**

Gates B and C pass with concrete evidence. All five supporting checks pass.

Gate A (first-time user under 5 minutes with no help) requires an external user and cannot be satisfied in an automated session. The infrastructure for Gate A is fully in place:
- Five-question Python builder (`simulate_decision`) — one call produces a valid packet.
- `ask` CLI shortcut (`python -m simulation_layer ask "..." --candidates "A:assumption" "B:assumption" --output-dir out`).
- Four named scoring frameworks with sensible defaults, accessible by name.
- README rewritten with honest framing and a five-minute path.

The operator can run Gate A by recruiting a first-time user and recording the timing fields above.
