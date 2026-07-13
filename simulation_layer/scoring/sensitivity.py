"""Assumption-confidence sensitivity analysis helpers."""

from __future__ import annotations

from dataclasses import replace
from typing import Mapping

from ..contracts import Assumption, ScenarioPacket, SimulationPacket, SimulationResultPacket
from .config import BranchScoringConfig
from .engine import BranchComparisonEngine


def packet_with_assumption_confidence_overrides(
    packet: SimulationPacket,
    overrides: Mapping[str, float],
) -> SimulationPacket:
    """Return a copied packet with selected assumption confidences overridden.

    Override keys may be:

    - ``assumption_id``
    - ``assumption_id.confidence``
    - ``shared.assumption_id``
    - ``scenario_id.assumption_id``
    - ``scenario_id.assumption_id.confidence``
    """

    if not overrides:
        return packet

    normalized_overrides = {
        _normalize_override_key(key): _normalize_confidence(value)
        for key, value in overrides.items()
    }
    index = _build_assumption_index(packet)
    for key in normalized_overrides:
        if key not in index:
            raise ValueError(f"Unknown assumption override target: {key!r}")

    shared_assumptions = [
        _replace_assumption_confidence(
            assumption,
            _override_for_assumption("shared", assumption.assumption_id, normalized_overrides),
        )
        for assumption in packet.shared_assumptions
    ]
    scenarios = [
        _replace_scenario_assumptions(scenario, normalized_overrides)
        for scenario in packet.scenarios
    ]
    shifted_packet = replace(
        packet,
        scenarios=scenarios,
        shared_assumptions=shared_assumptions,
    )
    shifted_packet.validate()
    return shifted_packet


def evaluate_with_assumption_confidence_overrides(
    packet: SimulationPacket,
    overrides: Mapping[str, float],
    *,
    config: BranchScoringConfig | None = None,
    enable_external_actor_preview: bool = False,
) -> SimulationResultPacket:
    """Evaluate a copied packet after deterministic assumption-confidence overrides."""

    shifted_packet = packet_with_assumption_confidence_overrides(packet, overrides)
    result = BranchComparisonEngine(
        config=config,
        enable_external_actor_preview=enable_external_actor_preview,
    ).evaluate(shifted_packet)
    result.validate_against_packet(shifted_packet)
    return result


def _normalize_override_key(raw_key: str) -> str:
    key = raw_key.strip()
    if not key:
        raise ValueError("Assumption override keys must be non-empty")
    if key.endswith(".confidence"):
        key = key[: -len(".confidence")]
    return key


def _normalize_confidence(value: float) -> float:
    confidence = float(value)
    if not 0.0 <= confidence <= 1.0:
        raise ValueError("Assumption override confidence values must be between 0.0 and 1.0")
    return confidence


def _build_assumption_index(packet: SimulationPacket) -> dict[str, tuple[str, str]]:
    scoped_keys: dict[str, tuple[str, str]] = {}
    id_counts: dict[str, int] = {}
    for assumption in packet.shared_assumptions:
        scoped_keys[f"shared.{assumption.assumption_id}"] = ("shared", assumption.assumption_id)
        id_counts[assumption.assumption_id] = id_counts.get(assumption.assumption_id, 0) + 1
    for scenario in packet.scenarios:
        for assumption in scenario.assumptions:
            scoped_keys[f"{scenario.scenario_id}.{assumption.assumption_id}"] = (
                scenario.scenario_id,
                assumption.assumption_id,
            )
            id_counts[assumption.assumption_id] = id_counts.get(assumption.assumption_id, 0) + 1

    index = dict(scoped_keys)
    for assumption_id, count in id_counts.items():
        if count == 1:
            matching = [
                target
                for scoped_key, target in scoped_keys.items()
                if scoped_key.endswith(f".{assumption_id}")
            ]
            index[assumption_id] = matching[0]
    return index


def _replace_scenario_assumptions(
    scenario: ScenarioPacket,
    overrides: Mapping[str, float],
) -> ScenarioPacket:
    assumptions = [
        _replace_assumption_confidence(
            assumption,
            _override_for_assumption(scenario.scenario_id, assumption.assumption_id, overrides),
        )
        for assumption in scenario.assumptions
    ]
    return replace(scenario, assumptions=assumptions)


def _override_for_assumption(
    scope: str,
    assumption_id: str,
    overrides: Mapping[str, float],
) -> float | None:
    scoped_key = f"{scope}.{assumption_id}"
    if scoped_key in overrides:
        return overrides[scoped_key]
    return overrides.get(assumption_id)


def _replace_assumption_confidence(
    assumption: Assumption,
    confidence: float | None,
) -> Assumption:
    if confidence is None:
        return replace(assumption)
    return replace(assumption, confidence=confidence)


__all__ = [
    "evaluate_with_assumption_confidence_overrides",
    "packet_with_assumption_confidence_overrides",
]
