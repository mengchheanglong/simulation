"""Mission Control multi-run history helpers."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Any

def build_mission_control_history_view(
    bundles: list[dict[str, Any]],
    *,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Build a compact multi-run Mission Control history view from bundle artifacts."""

    if not bundles:
        raise ValueError("mission control history view requires at least one bundle")

    ordered_bundles = sorted(
        bundles,
        key=lambda item: (
            item.get("bundle_metadata", {}).get("result_evaluated_at") or "",
            item.get("bundle_metadata", {}).get("packet_created_at") or "",
            item.get("simulation_id") or "",
        ),
    )
    favored_counts = Counter(bundle["compact_report"]["favored_scenario_id"] for bundle in ordered_bundles)
    confidence_values = [float(bundle["compact_report"]["overall_confidence"]) for bundle in ordered_bundles]
    high_sensitivity_counts = [
        int(bundle["assumption_summary"]["high_sensitivity_assumption_count"]) for bundle in ordered_bundles
    ]
    latest = ordered_bundles[-1]

    return {
        "schema_version": "sim.v0.mission_control_history_view.1",
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "bundle_count": len(ordered_bundles),
        "simulation_ids": [bundle["simulation_id"] for bundle in ordered_bundles],
        "favored_scenario_trend": [
            {"scenario_id": scenario_id, "count": count}
            for scenario_id, count in favored_counts.most_common()
        ],
        "confidence_summary": {
            "low": round(min(confidence_values), 4) if confidence_values else 0.0,
            "high": round(max(confidence_values), 4) if confidence_values else 0.0,
            "latest": round(confidence_values[-1], 4) if confidence_values else 0.0,
            "average": round(sum(confidence_values) / len(confidence_values), 4) if confidence_values else 0.0,
        },
        "calibration_summary": {
            "bundles_with_calibration_follow_up": sum(
                1 for bundle in ordered_bundles if bundle.get("calibration_follow_up") is not None
            ),
            "bundles_with_calibration_report_lineage": sum(
                1
                for bundle in ordered_bundles
                if bundle["lineage"].get("calibration_report_lineage_id") is not None
            ),
            "total_observed_records": sum(
                int(bundle["run_lineage_index"]["calibration_artifacts"]["observed_records"])
                for bundle in ordered_bundles
            ),
        },
        "assumption_trend": {
            "high_sensitivity_count_summary": {
                "low": min(high_sensitivity_counts) if high_sensitivity_counts else 0,
                "high": max(high_sensitivity_counts) if high_sensitivity_counts else 0,
                "latest": high_sensitivity_counts[-1] if high_sensitivity_counts else 0,
                "average": round(sum(high_sensitivity_counts) / len(high_sensitivity_counts), 4)
                if high_sensitivity_counts
                else 0.0,
            },
            "latest_top_assumption_ids": [
                entry["assumption_id"]
                for entry in latest["assumption_summary"].get("high_sensitivity_assumptions", [])[:3]
            ],
        },
        "external_actor_trend": build_external_actor_trend_summary(ordered_bundles),
        "latest_decision_snapshot": {
            "simulation_id": latest["simulation_id"],
            "favored_scenario_id": latest["compact_report"]["favored_scenario_id"],
            "recommended_validation_step_name": latest["compact_report"]["recommended_validation_step"]["name"],
            "recommended_validation_step_why_this_next": latest["compact_report"]["recommended_validation_step"][
                "why_this_next"
            ],
        },
        "latest_primary_brief": latest["primary_brief"],
        "bundle_summaries": [
            {
                "simulation_id": bundle["simulation_id"],
                "evaluated_at": bundle["bundle_metadata"]["result_evaluated_at"],
                "favored_scenario_id": bundle["compact_report"]["favored_scenario_id"],
                "overall_confidence": bundle["compact_report"]["overall_confidence"],
                "recommended_path_label": bundle["primary_brief"]["brief"]["recommended_path_label"],
                "observed_records": bundle["run_lineage_index"]["calibration_artifacts"]["observed_records"],
                "high_sensitivity_assumption_count": bundle["assumption_summary"][
                    "high_sensitivity_assumption_count"
                ],
                "external_actor_count": bundle["external_actor_summary"]["unique_actor_count"],
            }
            for bundle in ordered_bundles
        ],
    }

def build_external_actor_trend_summary(bundles: list[dict[str, Any]]) -> dict[str, Any]:
    summaries = [bundle["external_actor_summary"] for bundle in bundles]
    runs_with_assessment = [
        summary for summary in summaries if summary.get("scenario_count_with_external_actor_assessment", 0) > 0
    ]
    unique_actor_ids = sorted(
        {
            actor_id
            for summary in runs_with_assessment
            for actor_id in summary.get("unique_actor_ids", [])
        }
    )
    latest_summary = runs_with_assessment[-1] if runs_with_assessment else None

    return {
        "runs_with_external_actor_assessment": len(runs_with_assessment),
        "unique_actor_ids": unique_actor_ids,
        "latest_favored_actor_ids": (
            list(latest_summary.get("favored_primary_actor_ids", [])) if latest_summary is not None else []
        ),
        "latest_highest_centrality_actor_ids": (
            list(latest_summary.get("favored_highest_centrality_actor_ids", []))
            if latest_summary is not None
            else []
        ),
        "relationship_edge_count_summary": _build_mission_control_metric_trend_summary(
            [summary.get("favored_relationship_edge_count") for summary in runs_with_assessment]
        ),
        "competition_pressure_summary": _build_mission_control_metric_trend_summary(
            [summary.get("favored_competition_pressure") for summary in runs_with_assessment]
        ),
        "adoption_friction_summary": _build_mission_control_metric_trend_summary(
            [summary.get("favored_adoption_friction") for summary in runs_with_assessment]
        ),
        "ecosystem_support_summary": _build_mission_control_metric_trend_summary(
            [summary.get("favored_ecosystem_support") for summary in runs_with_assessment]
        ),
        "ecosystem_volatility_summary": _build_mission_control_metric_trend_summary(
            [summary.get("favored_ecosystem_volatility") for summary in runs_with_assessment]
        ),
    }

def _build_mission_control_metric_trend_summary(values: list[float | None]) -> dict[str, Any]:
    numeric_values = [float(value) for value in values if value is not None]
    if not numeric_values:
        return {
            "low": None,
            "high": None,
            "latest": None,
            "average": None,
            "delta_latest_vs_first": None,
            "direction": "unavailable",
        }

    delta = numeric_values[-1] - numeric_values[0]
    direction = "stable"
    if delta > 0.15:
        direction = "increasing"
    elif delta < -0.15:
        direction = "decreasing"

    return {
        "low": round(min(numeric_values), 4),
        "high": round(max(numeric_values), 4),
        "latest": round(numeric_values[-1], 4),
        "average": round(sum(numeric_values) / len(numeric_values), 4),
        "delta_latest_vs_first": round(delta, 4),
        "direction": direction,
    }

