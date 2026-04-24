"""Calibration helpers for Simulation Layer v0."""

from __future__ import annotations

from dataclasses import asdict, replace

from ..contracts import CalibrationRecord, LineageRecord, ObservedOutcome, SimulationResultPacket


def build_pending_calibration_records(result: SimulationResultPacket) -> list[CalibrationRecord]:
    """Create placeholder calibration records for later reality checks."""

    records = []
    for scenario_result in result.scenario_results:
        records.append(
            CalibrationRecord(
                schema_version="sim.v0.calibration.1",
                simulation_id=result.simulation_id,
                scenario_id=scenario_result.scenario_id,
                observed_at=None,
                outcome_status="pending",
                recorded_assumptions=scenario_result.assumptions,
                predicted_outcome_summary={
                    "weighted_score": scenario_result.weighted_score,
                    "scenario_confidence": scenario_result.scenario_confidence,
                    "upside": scenario_result.upside,
                    "downside": scenario_result.downside,
                    "actor_response_predictions": _predicted_actor_response_predictions(scenario_result),
                },
                actual_outcome_summary={},
                delta_notes=["Awaiting real-world observation."],
                confidence_adjustment_note="No adjustment yet; reality has not been observed.",
                source_result_lineage_id=result.lineage.lineage_id,
                lineage=LineageRecord(
                    lineage_id=f"{result.lineage.lineage_id}.calibration.{scenario_result.scenario_id}",
                    parent_lineage_id=result.lineage.lineage_id,
                    source_kind="calibration_record",
                    source_ref=scenario_result.scenario_id,
                ),
            )
        )
    for record in records:
        record.validate()
    return records


def update_calibration_record(
    record: CalibrationRecord,
    observed_outcome: ObservedOutcome,
) -> CalibrationRecord:
    """Update one calibration record with observed real-world outcome data."""

    record.validate()
    observed_outcome.validate()
    if record.simulation_id != observed_outcome.simulation_id:
        raise ValueError("observed outcome simulation_id must match the calibration record")
    if record.scenario_id != observed_outcome.scenario_id:
        raise ValueError("observed outcome scenario_id must match the calibration record")

    predicted_score = float(record.predicted_outcome_summary.get("weighted_score", 0.0))
    predicted_confidence = float(record.predicted_outcome_summary.get("scenario_confidence", 0.0))
    realized_score = float(observed_outcome.actual_outcome_summary["realized_score"])
    evidence_strength = float(observed_outcome.actual_outcome_summary["evidence_strength"])

    score_delta = realized_score - predicted_score
    evidence_delta = evidence_strength - predicted_confidence
    actor_response_alignment = _actor_response_alignment(
        predicted=record.predicted_outcome_summary.get("actor_response_predictions", []),
        observed=observed_outcome.actor_response_signals,
    )

    delta_notes = [
        _score_delta_note(score_delta),
        _evidence_delta_note(evidence_strength, predicted_confidence),
        _actor_response_delta_note(actor_response_alignment),
        f"Outcome status moved to '{observed_outcome.outcome_status}'.",
    ]
    delta_notes.extend(observed_outcome.observation_notes)
    actual_outcome_summary = dict(observed_outcome.actual_outcome_summary)
    actual_outcome_summary["actor_response_signals"] = [
        asdict(signal) for signal in observed_outcome.actor_response_signals
    ]

    updated = replace(
        record,
        observed_at=observed_outcome.observed_at,
        outcome_status=observed_outcome.outcome_status,
        actual_outcome_summary=actual_outcome_summary,
        delta_notes=delta_notes,
        confidence_adjustment_note=_confidence_adjustment_note(
            score_delta=score_delta,
            evidence_delta=evidence_delta,
            outcome_status=observed_outcome.outcome_status,
            actor_response_alignment=actor_response_alignment,
        ),
    )
    updated.validate()
    return updated


def update_calibration_records(
    records: list[CalibrationRecord],
    observed_outcomes: list[ObservedOutcome],
) -> list[CalibrationRecord]:
    """Apply observed outcomes to matching calibration records."""

    record_map = {(record.simulation_id, record.scenario_id): record for record in records}
    updates = {(item.simulation_id, item.scenario_id): item for item in observed_outcomes}
    updated_records: list[CalibrationRecord] = []

    for key, record in record_map.items():
        observed_outcome = updates.get(key)
        if observed_outcome is None:
            updated_records.append(record)
            continue
        updated_records.append(update_calibration_record(record, observed_outcome))

    for updated in updated_records:
        updated.validate()
    return updated_records


def _score_delta_note(score_delta: float) -> str:
    if abs(score_delta) < 0.5:
        return f"Realized score closely matched prediction (delta {score_delta:+.2f})."
    if score_delta > 0:
        return f"Realized score exceeded prediction by {score_delta:.2f} points."
    return f"Realized score lagged prediction by {abs(score_delta):.2f} points."


def _evidence_delta_note(evidence_strength: float, predicted_confidence: float) -> str:
    delta = evidence_strength - predicted_confidence
    if abs(delta) < 0.1:
        return (
            f"Observed evidence strength was close to predicted confidence "
            f"({evidence_strength:.2f} vs {predicted_confidence:.2f})."
        )
    if delta > 0:
        return (
            f"Observed evidence strength was stronger than predicted confidence "
            f"({evidence_strength:.2f} vs {predicted_confidence:.2f})."
        )
    return (
        f"Observed evidence strength was weaker than predicted confidence "
        f"({evidence_strength:.2f} vs {predicted_confidence:.2f})."
    )


def _confidence_adjustment_note(
    *,
    score_delta: float,
    evidence_delta: float,
    outcome_status: str,
    actor_response_alignment: dict[str, float | int],
) -> str:
    if outcome_status == "invalidated":
        return "Reduce confidence for similar scenarios; the observed outcome invalidated the predicted path."
    if (
        actor_response_alignment["observed_count"] > 0
        and actor_response_alignment["kind_match_rate"] < 0.5
    ):
        return "Reduce confidence modestly for similar scenarios; external actor responses diverged from the predicted path."
    if score_delta > 0.75 and evidence_delta > 0.1:
        return "Increase confidence modestly for similar scenarios; reality outperformed prediction with stronger evidence."
    if score_delta < -0.75 or evidence_delta < -0.1:
        return "Reduce confidence modestly for similar scenarios; reality underperformed the prediction."
    return "Hold confidence nearly steady; observed reality remained close enough to the original prediction."


def _predicted_actor_response_predictions(scenario_result) -> list[dict[str, object]]:
    assessment = scenario_result.external_actor_assessment
    if assessment is None:
        return []
    return [
        {
            "actor_id": response.actor_id,
            "actor_label": response.actor_label,
            "response_kind": response.response_kind,
            "response_timing": response.response_timing,
            "response_intensity": round(response.response_intensity, 4),
        }
        for response in assessment.actor_responses
    ]


def _actor_response_alignment(
    *,
    predicted: object,
    observed: list,
) -> dict[str, float | int]:
    predicted_items = predicted if isinstance(predicted, list) else []
    predicted_by_actor = {
        str(item.get("actor_id")): item
        for item in predicted_items
        if isinstance(item, dict) and item.get("actor_id")
    }
    if not observed:
        return {
            "predicted_count": len(predicted_by_actor),
            "observed_count": 0,
            "kind_match_rate": 0.0,
            "timing_match_rate": 0.0,
            "mean_intensity_gap": 0.0,
        }

    kind_matches = 0
    timing_matches = 0
    matched_count = 0
    intensity_gaps: list[float] = []
    for signal in observed:
        predicted_signal = predicted_by_actor.get(signal.actor_id)
        if predicted_signal is None:
            continue
        matched_count += 1
        if predicted_signal.get("response_kind") == signal.observed_response_kind:
            kind_matches += 1
        if predicted_signal.get("response_timing") == signal.observed_timing:
            timing_matches += 1
        predicted_intensity = float(predicted_signal.get("response_intensity", 0.0))
        intensity_gaps.append(abs(signal.observed_intensity - predicted_intensity))

    denominator = max(1, len(observed))
    return {
        "predicted_count": len(predicted_by_actor),
        "observed_count": len(observed),
        "kind_match_rate": round(kind_matches / denominator, 4),
        "timing_match_rate": round(timing_matches / denominator, 4),
        "mean_intensity_gap": round(sum(intensity_gaps) / max(1, len(intensity_gaps)), 4),
    }


def _actor_response_delta_note(alignment: dict[str, float | int]) -> str:
    observed_count = int(alignment["observed_count"])
    if observed_count == 0:
        return "No observed external actor response signals were recorded."
    if float(alignment["kind_match_rate"]) >= 0.75 and float(alignment["timing_match_rate"]) >= 0.5:
        return (
            "Observed external actor responses broadly matched the prediction "
            f"(kind match {float(alignment['kind_match_rate']):.2f}, timing match {float(alignment['timing_match_rate']):.2f})."
        )
    return (
        "Observed external actor responses diverged from the prediction "
        f"(kind match {float(alignment['kind_match_rate']):.2f}, timing match {float(alignment['timing_match_rate']):.2f})."
    )
