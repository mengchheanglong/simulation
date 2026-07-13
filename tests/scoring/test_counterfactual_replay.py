from __future__ import annotations

import json

from simulation_layer.calibration import (
    build_counterfactual_replay_corpus,
    build_pending_calibration_records,
    update_calibration_records,
)
from simulation_layer.cli import cmd_run, cmd_update_calibration
from simulation_layer.contracts import ObservedOutcome
from simulation_layer.examples.fixtures import build_minimal_example_simulation_packet
from simulation_layer.io.serde import write_json
from simulation_layer.scoring.engine import BranchComparisonEngine


def _observed_outcome(simulation_id: str, scenario_id: str, realized_score: float) -> ObservedOutcome:
    outcome = ObservedOutcome(
        schema_version="sim.v0.observed_outcome.1",
        simulation_id=simulation_id,
        scenario_id=scenario_id,
        observed_at="2026-06-24T10:00:00+00:00",
        outcome_status="observed",
        actual_outcome_summary={
            "realized_score": realized_score,
            "evidence_strength": 0.82,
            "observed_upside": ["Observed evidence favored this path."],
            "observed_downside": [],
        },
        actor_response_signals=[],
        observation_notes=["Counterfactual replay test outcome."],
        source_observation_ref="test:counterfactual",
    )
    outcome.validate()
    return outcome


def test_counterfactual_replay_marks_observed_favored_path_change() -> None:
    packet = build_minimal_example_simulation_packet()
    result = BranchComparisonEngine().evaluate(packet)
    favored = result.comparison.favored_scenario_id
    runner_up = next(item.scenario_id for item in result.scenario_results if item.scenario_id != favored)
    records = build_pending_calibration_records(result)
    observed = [_observed_outcome(result.simulation_id, runner_up, 9.0)]

    updated = update_calibration_records(records, observed)
    corpus = build_counterfactual_replay_corpus(packet, result, updated, observed)

    assert corpus["schema_version"] == "sim.v0.counterfactual_replay_corpus.1"
    assert corpus["corpus_summary"]["case_count"] == 1
    assert corpus["corpus_summary"]["favored_path_change_count"] == 1
    case = corpus["replay_cases"][0]
    assert case["baseline_favored_scenario_id"] == favored
    assert case["latest_favored_scenario_id"] == runner_up
    assert case["favored_path_changed"] is True
    assert "favored_path" in case["changed_sections"]
    assert "calibration" in case["changed_sections"]


def test_update_calibration_writes_counterfactual_replay_when_run_context_exists(tmp_path) -> None:
    packet_path = tmp_path / "packet.json"
    output_dir = tmp_path / "run"
    packet = build_minimal_example_simulation_packet()
    write_json(packet_path, packet.to_dict())
    cmd_run(str(packet_path), str(output_dir), True, None, False)

    result = json.loads((output_dir / "simulation_result.json").read_text(encoding="utf-8"))
    favored = result["comparison"]["favored_scenario_id"]
    runner_up = next(item["scenario_id"] for item in result["scenario_results"] if item["scenario_id"] != favored)
    observed_path = tmp_path / "observed_outcomes.json"
    write_json(
        observed_path,
        [_observed_outcome(result["simulation_id"], runner_up, 9.0).to_dict()],
    )

    cmd_update_calibration(
        str(output_dir / "calibration_records.json"),
        str(observed_path),
        str(output_dir),
    )

    replay_path = output_dir / "counterfactual_replay_corpus.json"
    assert replay_path.exists()
    corpus = json.loads(replay_path.read_text(encoding="utf-8"))
    assert corpus["corpus_summary"]["case_count"] == 1
    assert corpus["replay_cases"][0]["latest_favored_scenario_id"] == runner_up
