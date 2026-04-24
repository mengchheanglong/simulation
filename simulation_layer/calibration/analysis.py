"""Calibration analysis/report helpers for Simulation Layer v0."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Any

from ..contracts import CalibrationRecord


def build_calibration_report(
    records: list[CalibrationRecord],
    *,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Build a deterministic calibration analysis report from updated records."""

    validated = []
    for record in records:
        record.validate()
        if record.outcome_status == "pending":
            continue
        validated.append(record)

    generated_at_value = generated_at or datetime.now(timezone.utc).isoformat()
    source_result_lineage_ids = sorted(
        {
            record.source_result_lineage_id
            for record in records
            if record.source_result_lineage_id
        }
    )
    parent_lineage_id = source_result_lineage_ids[0] if len(source_result_lineage_ids) == 1 else None
    simulation_id = records[0].simulation_id if records else "unknown_simulation"

    score_errors = [abs(_score_delta(record)) for record in validated]
    evidence_gaps = [abs(_evidence_delta(record)) for record in validated]
    actor_response_alignments = [_actor_response_alignment(record) for record in validated]
    observed_actor_alignments = [
        alignment for alignment in actor_response_alignments if alignment["observed_count"] > 0
    ]
    recurring_patterns = _recurring_miss_patterns(validated)
    mismatch_breakdown = _mismatch_breakdown(validated, actor_response_alignments)

    ranked = sorted(
        (
            {
                "scenario_id": record.scenario_id,
                "outcome_status": record.outcome_status,
                "score_delta": round(_score_delta(record), 4),
                "evidence_delta": round(_evidence_delta(record), 4),
            }
            for record in validated
        ),
        key=lambda item: (abs(item["score_delta"]), abs(item["evidence_delta"]), item["scenario_id"]),
    )

    return {
        "schema_version": "sim.v0.calibration_report.1",
        "generated_at": generated_at_value,
        "lineage": {
            "lineage_id": f"calibration_report.{simulation_id}",
            "parent_lineage_id": parent_lineage_id,
            "source_kind": "calibration_report",
            "source_ref": simulation_id,
            "source_result_lineage_ids": source_result_lineage_ids,
        },
        "total_records": len(records),
        "observed_records": len(validated),
        "status_counts": dict(Counter(record.outcome_status for record in records)),
        "metrics": {
            "mean_absolute_score_error": round(_mean(score_errors), 4),
            "mean_absolute_evidence_gap": round(_mean(evidence_gaps), 4),
            "invalidated_rate": round(_rate(records, "invalidated"), 4),
            "partial_rate": round(_rate(records, "partial"), 4),
            "observed_actor_response_records": len(observed_actor_alignments),
            "actor_response_kind_match_rate": round(
                _mean(
                    [
                        float(alignment["kind_match_rate"])
                        for alignment in observed_actor_alignments
                    ]
                ),
                4,
            ),
            "actor_response_timing_match_rate": round(
                _mean(
                    [
                        float(alignment["timing_match_rate"])
                        for alignment in observed_actor_alignments
                    ]
                ),
                4,
            ),
            "mean_actor_response_intensity_gap": round(
                _mean(
                    [
                        float(alignment["mean_intensity_gap"])
                        for alignment in observed_actor_alignments
                    ]
                ),
                4,
            ),
        },
        "calibration_readiness": _calibration_readiness(records, validated, observed_actor_alignments),
        "mismatch_breakdown": mismatch_breakdown,
        "best_calibrated_scenarios": ranked[:2],
        "worst_calibrated_scenarios": list(reversed(ranked[-2:])),
        "recurring_miss_patterns": recurring_patterns,
        "recommendations": _recommendations(recurring_patterns, records),
    }


def build_calibration_history_view(
    reports: list[dict[str, Any]],
    *,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Build a compact multi-run calibration learning history view."""

    if not reports:
        raise ValueError("calibration history view requires at least one report")

    ordered_reports = sorted(
        reports,
        key=lambda item: (
            item.get("generated_at") or "",
            item.get("lineage", {}).get("source_ref") or "",
        ),
    )
    readiness_statuses = [str(report["calibration_readiness"]["status"]) for report in ordered_reports]
    pattern_counts: Counter[str] = Counter()
    recommendation_counts: Counter[str] = Counter()
    for report in ordered_reports:
        for pattern in report.get("recurring_miss_patterns", []):
            if isinstance(pattern, dict) and pattern.get("pattern"):
                pattern_counts[str(pattern["pattern"])] += int(pattern.get("count", 0))
        for recommendation in report.get("recommendations", []):
            recommendation_counts[str(recommendation)] += 1

    return {
        "schema_version": "sim.v0.calibration_history_view.1",
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "report_count": len(ordered_reports),
        "simulation_ids": [str(report["lineage"]["source_ref"]) for report in ordered_reports],
        "readiness_summary": {
            "status_counts": dict(Counter(readiness_statuses)),
            "latest_status": readiness_statuses[-1],
            "status_changed": len(set(readiness_statuses)) > 1,
            "latest_reasons": list(ordered_reports[-1]["calibration_readiness"]["reasons"]),
        },
        "metric_trends": {
            "mean_absolute_score_error_summary": _build_metric_trend_summary(
                [
                    float(report["metrics"]["mean_absolute_score_error"])
                    for report in ordered_reports
                ]
            ),
            "mean_absolute_evidence_gap_summary": _build_metric_trend_summary(
                [
                    float(report["metrics"]["mean_absolute_evidence_gap"])
                    for report in ordered_reports
                ]
            ),
            "actor_response_kind_match_rate_summary": _build_metric_trend_summary(
                [
                    float(report["metrics"]["actor_response_kind_match_rate"])
                    for report in ordered_reports
                    if int(report["metrics"]["observed_actor_response_records"]) > 0
                ]
            ),
            "actor_response_timing_match_rate_summary": _build_metric_trend_summary(
                [
                    float(report["metrics"]["actor_response_timing_match_rate"])
                    for report in ordered_reports
                    if int(report["metrics"]["observed_actor_response_records"]) > 0
                ]
            ),
            "mean_actor_response_intensity_gap_summary": _build_metric_trend_summary(
                [
                    float(report["metrics"]["mean_actor_response_intensity_gap"])
                    for report in ordered_reports
                    if int(report["metrics"]["observed_actor_response_records"]) > 0
                ]
            ),
        },
        "recurring_pattern_totals": [
            {"pattern": pattern, "count": count}
            for pattern, count in pattern_counts.most_common()
        ],
        "learning_priorities": [
            recommendation
            for recommendation, _ in recommendation_counts.most_common(3)
        ],
        "report_summaries": [
            {
                "simulation_id": str(report["lineage"]["source_ref"]),
                "generated_at": str(report["generated_at"]),
                "readiness_status": str(report["calibration_readiness"]["status"]),
                "observed_records": int(report["observed_records"]),
                "mean_absolute_score_error": float(report["metrics"]["mean_absolute_score_error"]),
                "mean_absolute_evidence_gap": float(report["metrics"]["mean_absolute_evidence_gap"]),
                "observed_actor_response_records": int(report["metrics"]["observed_actor_response_records"]),
                "top_recurring_pattern": (
                    report["recurring_miss_patterns"][0]["pattern"]
                    if report.get("recurring_miss_patterns")
                    else None
                ),
            }
            for report in ordered_reports
        ],
    }


def _score_delta(record: CalibrationRecord) -> float:
    predicted = float(record.predicted_outcome_summary.get("weighted_score", 0.0))
    realized = float(record.actual_outcome_summary.get("realized_score", predicted))
    return realized - predicted


def _evidence_delta(record: CalibrationRecord) -> float:
    predicted = float(record.predicted_outcome_summary.get("scenario_confidence", 0.0))
    realized = float(record.actual_outcome_summary.get("evidence_strength", predicted))
    return realized - predicted


def _mean(values: list[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


def _rate(records: list[CalibrationRecord], status: str) -> float:
    if not records:
        return 0.0
    return sum(1 for record in records if record.outcome_status == status) / len(records)


def _recurring_miss_patterns(records: list[CalibrationRecord]) -> list[dict[str, Any]]:
    pattern_counts: Counter[str] = Counter()
    for record in records:
        if abs(_score_delta(record)) >= 0.75 or record.outcome_status == "invalidated":
            for assumption in record.recorded_assumptions:
                pattern_counts[f"type:{assumption.type}"] += 1
                if assumption.sensitivity == "high":
                    pattern_counts["sensitivity:high"] += 1
                if assumption.source_type:
                    pattern_counts[f"source:{assumption.source_type}"] += 1
        alignment = _actor_response_alignment(record)
        if alignment["observed_count"] > 0 and float(alignment["kind_match_rate"]) < 0.75:
            pattern_counts["actor_response:kind_mismatch"] += 1
        if alignment["observed_count"] > 0 and float(alignment["timing_match_rate"]) < 0.75:
            pattern_counts["actor_response:timing_mismatch"] += 1

    ranked = pattern_counts.most_common()
    return [
        {"pattern": pattern, "count": count}
        for pattern, count in ranked
    ]


def _recommendations(patterns: list[dict[str, Any]], records: list[CalibrationRecord]) -> list[str]:
    recommendations: list[str] = []
    if any(record.outcome_status == "invalidated" for record in records):
        recommendations.append("Review invalidated scenarios before reusing similar branch assumptions.")
    if any(item["pattern"] == "sensitivity:high" and item["count"] >= 2 for item in patterns):
        recommendations.append("Treat high-sensitivity assumptions as primary validation targets in future runs.")
    if any(item["pattern"].startswith("source:operator_judgment") for item in patterns):
        recommendations.append("Cross-check operator-judgment assumptions with stronger external evidence before ranking scenarios.")
    if any(item["pattern"].startswith("type:market") for item in patterns):
        recommendations.append("Increase direct market testing when market assumptions dominate calibration misses.")
    if any(item["pattern"] == "actor_response:kind_mismatch" for item in patterns):
        recommendations.append("Tighten external actor response assumptions before reusing similar ecosystem forecasts.")
    if any(item["pattern"] == "actor_response:timing_mismatch" for item in patterns):
        recommendations.append("Re-check timing assumptions for external actor reactions before treating timing forecasts as stable.")
    if not recommendations:
        recommendations.append("Calibration is relatively stable; keep comparing predicted confidence against observed evidence strength.")
    return recommendations


def _calibration_readiness(
    records: list[CalibrationRecord],
    validated: list[CalibrationRecord],
    observed_actor_alignments: list[dict[str, float | int]],
) -> dict[str, Any]:
    observed_coverage = _safe_ratio(len(validated), len(records))
    actor_response_coverage = _safe_ratio(len(observed_actor_alignments), len(validated))
    invalidated_rate = _rate(records, "invalidated")
    mean_score_error = _mean([abs(_score_delta(record)) for record in validated])

    reasons: list[str] = []
    if observed_coverage < 0.5:
        reasons.append("Observed outcome coverage is still thin relative to total calibration records.")
    if invalidated_rate >= 0.3:
        reasons.append("Invalidated scenarios are still common enough to treat forecasts cautiously.")
    if mean_score_error >= 1.0:
        reasons.append("Score mismatch remains material enough to require more real-world validation.")
    if actor_response_coverage > 0.0 and actor_response_coverage < 0.5:
        reasons.append("External actor calibration coverage is present but still sparse.")

    if not reasons and observed_coverage >= 0.75 and mean_score_error < 0.75 and invalidated_rate < 0.2:
        status = "ready"
        reasons.append("Observed coverage and mismatch levels are stable enough for reuse with normal caution.")
    elif not reasons:
        status = "watch"
        reasons.append("Calibration is usable, but still benefits from more observed outcomes before broad reuse.")
    else:
        status = "needs_attention"

    return {
        "status": status,
        "observed_coverage": round(observed_coverage, 4),
        "actor_response_coverage": round(actor_response_coverage, 4),
        "reasons": reasons,
    }


def _mismatch_breakdown(
    records: list[CalibrationRecord],
    actor_response_alignments: list[dict[str, float | int]],
) -> dict[str, Any]:
    score_ranked = sorted(
        (
            {
                "scenario_id": record.scenario_id,
                "absolute_error": round(abs(_score_delta(record)), 4),
            }
            for record in records
        ),
        key=lambda item: (-float(item["absolute_error"]), item["scenario_id"]),
    )
    evidence_ranked = sorted(
        (
            {
                "scenario_id": record.scenario_id,
                "absolute_gap": round(abs(_evidence_delta(record)), 4),
            }
            for record in records
        ),
        key=lambda item: (-float(item["absolute_gap"]), item["scenario_id"]),
    )
    actor_ranked = sorted(
        (
            {
                "scenario_id": record.scenario_id,
                "kind_match_rate": round(float(alignment["kind_match_rate"]), 4),
                "timing_match_rate": round(float(alignment["timing_match_rate"]), 4),
                "mean_intensity_gap": round(float(alignment["mean_intensity_gap"]), 4),
            }
            for record, alignment in zip(records, actor_response_alignments, strict=False)
            if alignment["observed_count"] > 0
        ),
        key=lambda item: (item["kind_match_rate"], item["timing_match_rate"], -item["mean_intensity_gap"], item["scenario_id"]),
    )
    return {
        "score_mismatch": {
            "mean_absolute_error": round(_mean([abs(_score_delta(record)) for record in records]), 4),
            "worst_scenarios": score_ranked[:2],
        },
        "evidence_mismatch": {
            "mean_absolute_gap": round(_mean([abs(_evidence_delta(record)) for record in records]), 4),
            "worst_scenarios": evidence_ranked[:2],
        },
        "actor_response_mismatch": {
            "observed_records": len(actor_ranked),
            "mean_kind_match_rate": round(
                _mean([float(alignment["kind_match_rate"]) for alignment in actor_response_alignments if alignment["observed_count"] > 0]),
                4,
            ),
            "mean_timing_match_rate": round(
                _mean([float(alignment["timing_match_rate"]) for alignment in actor_response_alignments if alignment["observed_count"] > 0]),
                4,
            ),
            "mean_intensity_gap": round(
                _mean([float(alignment["mean_intensity_gap"]) for alignment in actor_response_alignments if alignment["observed_count"] > 0]),
                4,
            ),
            "worst_scenarios": actor_ranked[:2],
        },
    }


def _actor_response_alignment(record: CalibrationRecord) -> dict[str, float | int]:
    predicted = record.predicted_outcome_summary.get("actor_response_predictions", [])
    observed = record.actual_outcome_summary.get("actor_response_signals", [])
    predicted_by_actor = {
        str(item.get("actor_id")): item
        for item in predicted
        if isinstance(item, dict) and item.get("actor_id")
    }
    observed_items = [item for item in observed if isinstance(item, dict) and item.get("actor_id")]
    if not observed_items:
        return {
            "observed_count": 0,
            "kind_match_rate": 0.0,
            "timing_match_rate": 0.0,
            "mean_intensity_gap": 0.0,
        }

    kind_matches = 0
    timing_matches = 0
    intensity_gaps: list[float] = []
    for item in observed_items:
        predicted_item = predicted_by_actor.get(str(item["actor_id"]))
        if predicted_item is None:
            continue
        if predicted_item.get("response_kind") == item.get("observed_response_kind"):
            kind_matches += 1
        if predicted_item.get("response_timing") == item.get("observed_timing"):
            timing_matches += 1
        intensity_gaps.append(
            abs(float(predicted_item.get("response_intensity", 0.0)) - float(item.get("observed_intensity", 0.0)))
        )

    denominator = max(1, len(observed_items))
    return {
        "observed_count": len(observed_items),
        "kind_match_rate": kind_matches / denominator,
        "timing_match_rate": timing_matches / denominator,
        "mean_intensity_gap": _mean(intensity_gaps),
    }


def _safe_ratio(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    return numerator / denominator


def _build_metric_trend_summary(values: list[float]) -> dict[str, Any]:
    if not values:
        return {
            "low": None,
            "high": None,
            "latest": None,
            "average": None,
            "delta_latest_vs_first": None,
            "direction": "unavailable",
        }

    delta = values[-1] - values[0]
    direction = "stable"
    if delta > 0.15:
        direction = "increasing"
    elif delta < -0.15:
        direction = "decreasing"

    return {
        "low": round(min(values), 4),
        "high": round(max(values), 4),
        "latest": round(values[-1], 4),
        "average": round(sum(values) / len(values), 4),
        "delta_latest_vs_first": round(delta, 4),
        "direction": direction,
    }
