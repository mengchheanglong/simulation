from __future__ import annotations

import pytest

from simulation_layer.examples import simulate_decision
from simulation_layer.examples.fixtures import build_example_simulation_packet
from simulation_layer.scoring.engine import BranchComparisonEngine
from simulation_layer.scoring.sensitivity import (
    evaluate_with_assumption_confidence_overrides,
    packet_with_assumption_confidence_overrides,
)


def test_assumption_confidence_override_returns_valid_shifted_packet() -> None:
    packet = build_example_simulation_packet()

    shifted = packet_with_assumption_confidence_overrides(
        packet,
        {"scenario_mixed_mode.c1.confidence": 0.2},
    )

    shifted.validate()
    original_c1 = next(
        assumption
        for scenario in packet.scenarios
        if scenario.scenario_id == "scenario_mixed_mode"
        for assumption in scenario.assumptions
        if assumption.assumption_id == "c1"
    )
    shifted_c1 = next(
        assumption
        for scenario in shifted.scenarios
        if scenario.scenario_id == "scenario_mixed_mode"
        for assumption in scenario.assumptions
        if assumption.assumption_id == "c1"
    )
    assert original_c1.confidence == 0.55
    assert shifted_c1.confidence == 0.2


def test_non_ranking_shared_override_keeps_ranking_stable() -> None:
    packet = build_example_simulation_packet()
    baseline = BranchComparisonEngine().evaluate(packet)

    shifted = evaluate_with_assumption_confidence_overrides(
        packet,
        {"shared.shared_1.confidence": 0.01},
    )

    assert shifted.comparison.ranking == baseline.comparison.ranking
    shifted.validate_against_packet(
        packet_with_assumption_confidence_overrides(packet, {"shared.shared_1.confidence": 0.01})
    )


def test_decision_driving_override_can_flip_ranking() -> None:
    result = simulate_decision(
        decision_question="Which path should we test?",
        candidates=[
            {
                "name": "Path A",
                "core_assumption": "Path A will create the stronger signal.",
                "confidence": 0.95,
                "sensitivity": "high",
            },
            {
                "name": "Path B",
                "core_assumption": "Path B will create the stronger signal.",
                "confidence": 0.05,
                "sensitivity": "high",
            },
        ],
    )

    shifted = result.with_overrides(
        {
            "a_1_path_a.confidence": 0.05,
            "a_2_path_b.confidence": 0.95,
        }
    )

    assert result.result.comparison.ranking[0] == "scenario_path_a"
    assert shifted.result.comparison.ranking[0] == "scenario_path_b"
    shifted.result.validate_against_packet(shifted.packet)


def test_unknown_or_invalid_assumption_override_is_rejected() -> None:
    packet = build_example_simulation_packet()

    with pytest.raises(ValueError, match="Unknown assumption override target"):
        packet_with_assumption_confidence_overrides(packet, {"missing.confidence": 0.5})

    with pytest.raises(ValueError, match="between 0.0 and 1.0"):
        packet_with_assumption_confidence_overrides(packet, {"c1.confidence": 1.2})
