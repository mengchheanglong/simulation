"""Counterfactual replay corpus builder for observed calibration outcomes."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from ..contracts import CalibrationRecord, ObservedOutcome, SimulationPacket, SimulationResultPacket


def build_counterfactual_replay_corpus(
    packet: SimulationPacket,
    baseline_result: SimulationResultPacket,
    updated_records: list[CalibrationRecord],
    observed_outcomes: list[ObservedOutcome],
    *,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Build a bounded replay corpus from observed outcomes.

    This does not invent outcomes for unobserved branches and does not alter
    scoring semantics. It compares the original favored path with the strongest
    observed outcome evidence available for the same copied packet.
    """

    packet.validate()
    baseline_result.validate_against_packet(packet)
    for record in updated_records:
        record.validate()
    for outcome in observed_outcomes:
        outcome.validate()

    observed_records = [
        record
        for record in updated_records
        if record.outcome_status != "pending" and record.actual_outcome_summary
    ]
    cases = []
    if observed_records:
        baseline_favored = baseline_result.comparison.favored_scenario_id
        observed_favored = _select_observed_favored_scenario(observed_records)
        confidence_delta = round(
            float(observed_favored.actual_outcome_summary.get("evidence_strength", 0.0))
            - float(baseline_result.confidence_band.overall_confidence),
            4,
        )
        favored_path_changed = baseline_favored != observed_favored.scenario_id
        cases.append(
            {
                "case_id": f"replay_observed_outcomes_{baseline_result.simulation_id}",
                "baseline_simulation_id": baseline_result.simulation_id,
                "latest_simulation_id": f"{baseline_result.simulation_id}.observed",
                "baseline_favored_scenario_id": baseline_favored,
                "latest_favored_scenario_id": observed_favored.scenario_id,
                "favored_path_changed": favored_path_changed,
                "confidence_delta": confidence_delta,
                "changed_sections": _changed_sections(
                    favored_path_changed=favored_path_changed,
                    confidence_delta=confidence_delta,
                    records=observed_records,
                ),
                "learning_priority": _learning_priority(
                    favored_path_changed=favored_path_changed,
                    records=observed_records,
                ),
            }
        )

    actor_enabled_case_count = 0
    if cases and (
        packet.kernel_snapshot.external_actor_projections
        or any(_has_actor_observations(record) for record in observed_records)
    ):
        actor_enabled_case_count = len(cases)

    return {
        "schema_version": "sim.v0.counterfactual_replay_corpus.1",
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "corpus_summary": {
            "case_count": len(cases),
            "favored_path_change_count": sum(1 for case in cases if case["favored_path_changed"]),
            "actor_enabled_case_count": actor_enabled_case_count,
        },
        "replay_cases": cases,
    }


def _select_observed_favored_scenario(records: list[CalibrationRecord]) -> CalibrationRecord:
    return max(
        records,
        key=lambda record: (
            float(record.actual_outcome_summary.get("realized_score", 0.0)),
            float(record.actual_outcome_summary.get("evidence_strength", 0.0)),
            record.scenario_id,
        ),
    )


def _changed_sections(
    *,
    favored_path_changed: bool,
    confidence_delta: float,
    records: list[CalibrationRecord],
) -> list[str]:
    sections = ["calibration"]
    if favored_path_changed:
        sections.append("favored_path")
    if abs(confidence_delta) >= 0.1:
        sections.append("confidence")
    if any(record.outcome_status in {"partial", "invalidated"} for record in records):
        sections.append("risk")
        sections.append("assumptions")
    if any(_has_actor_observations(record) for record in records):
        sections.append("external_actors")
    sections.append("recommendation")
    return sections


def _learning_priority(
    *,
    favored_path_changed: bool,
    records: list[CalibrationRecord],
) -> str:
    if favored_path_changed:
        return "Review favored-path sensitivity to observed outcome evidence."
    if any(record.outcome_status == "invalidated" for record in records):
        return "Review invalidated scenario assumptions before reusing similar decisions."
    if any(abs(_score_delta(record)) >= 0.75 for record in records):
        return "Review scenarios with large realized-score gaps before trusting similar forecasts."
    return "Use observed evidence to calibrate similar future decisions without changing engine semantics."


def _score_delta(record: CalibrationRecord) -> float:
    return float(record.actual_outcome_summary.get("realized_score", 0.0)) - float(
        record.predicted_outcome_summary.get("weighted_score", 0.0)
    )


def _has_actor_observations(record: CalibrationRecord) -> bool:
    actor_signals = record.actual_outcome_summary.get("actor_response_signals", [])
    return bool(actor_signals)


__all__ = ["build_counterfactual_replay_corpus"]
