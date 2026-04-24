"""Run-level lineage index and multi-run history views for Simulation Layer v0."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from ..contracts import CalibrationRecord, SimulationPacket, SimulationResultPacket


def build_run_lineage_index(
    packet: SimulationPacket,
    result: SimulationResultPacket,
    *,
    calibration_records: list[CalibrationRecord] | None = None,
    calibration_report: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a compact per-run lineage artifact for Mission Control consumption."""

    packet.validate()
    result.validate_against_packet(packet)

    records = calibration_records or []
    for record in records:
        record.validate()
        if record.simulation_id != packet.simulation_id:
            raise ValueError("calibration record simulation_id must match the packet simulation_id")

    status_counts = dict(Counter(record.outcome_status for record in records))
    source_result_lineage_ids = sorted(
        {
            record.source_result_lineage_id
            for record in records
            if record.source_result_lineage_id
        }
    )
    if calibration_report is not None and calibration_report.get("lineage", {}).get("source_result_lineage_ids"):
        source_result_lineage_ids = sorted(calibration_report["lineage"]["source_result_lineage_ids"])

    record_count = len(records)
    observed_records = sum(1 for record in records if record.outcome_status != "pending")
    if calibration_report is not None:
        record_count = max(record_count, int(calibration_report.get("total_records", record_count)))
        observed_records = max(
            observed_records,
            int(calibration_report.get("observed_records", observed_records)),
        )
        if not status_counts and isinstance(calibration_report.get("status_counts"), dict):
            status_counts = dict(calibration_report["status_counts"])

    calibration_summary: dict[str, Any] = {
        "has_records": bool(records) or record_count > 0,
        "record_count": record_count,
        "observed_records": observed_records,
        "status_counts": status_counts,
        "source_result_lineage_ids": source_result_lineage_ids,
        "report_available": calibration_report is not None,
        "report_generated_at": calibration_report.get("generated_at") if calibration_report else None,
        "report_lineage_id": calibration_report.get("lineage", {}).get("lineage_id") if calibration_report else None,
        "report_parent_lineage_id": (
            calibration_report.get("lineage", {}).get("parent_lineage_id")
            if calibration_report
            else None
        ),
    }
    external_actor_summary = _build_run_external_actor_summary(result)

    return {
        "schema_version": "sim.v0.run_lineage_index.1",
        "simulation_id": packet.simulation_id,
        "decision_question": packet.decision_question,
        "goal": {
            "goal_id": packet.goal.goal_id,
            "goal_statement": packet.goal.goal_statement,
            "time_horizon": packet.goal.time_horizon,
        },
        "packet_artifact": {
            "schema_version": packet.schema_version,
            "created_at": packet.run_metadata.created_at,
            "lineage_id": packet.lineage.lineage_id,
            "source_kind": packet.lineage.source_kind,
            "source_ref": packet.lineage.source_ref,
            "copied_state_source": packet.kernel_snapshot.copied_state_source,
            "kernel_snapshot_id": packet.kernel_snapshot.snapshot_id,
        },
        "result_artifact": {
            "schema_version": result.schema_version,
            "simulator_version": result.simulator_version,
            "evaluated_at": result.evaluated_at,
            "favored_scenario_id": result.comparison.favored_scenario_id,
            "overall_confidence": result.confidence_band.overall_confidence,
            "confidence_label": result.confidence_band.label,
            "lineage_id": result.lineage.lineage_id,
            "parent_lineage_id": result.lineage.parent_lineage_id,
            "source_packet_lineage_id": result.source_packet_lineage_id,
        },
        "calibration_artifacts": calibration_summary,
        "external_actor_summary": external_actor_summary,
        "scenario_ranking": list(result.comparison.ranking),
        "recommended_validation_step": {
            "name": result.recommended_validation_step.name,
            "why_this_next": result.recommended_validation_step.why_this_next,
        },
        "lineage_chain": {
            "packet_lineage_id": packet.lineage.lineage_id,
            "result_lineage_id": result.lineage.lineage_id,
            "calibration_report_lineage_id": calibration_summary["report_lineage_id"],
        },
    }


def build_run_history_view(
    run_indexes: list[dict[str, Any]],
    *,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Build a compact history view across multiple run lineage indexes."""

    ordered_runs = sorted(
        run_indexes,
        key=lambda item: (
            item.get("result_artifact", {}).get("evaluated_at") or "",
            item.get("packet_artifact", {}).get("created_at") or "",
            item.get("simulation_id") or "",
        ),
    )
    favored_counts = Counter(item["result_artifact"]["favored_scenario_id"] for item in ordered_runs)
    confidence_values = [float(item["result_artifact"]["overall_confidence"]) for item in ordered_runs]
    external_actor_trend = _build_external_actor_trend(ordered_runs)

    return {
        "schema_version": "sim.v0.run_history_view.1",
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "total_runs": len(ordered_runs),
        "simulation_ids": [item["simulation_id"] for item in ordered_runs],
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
            "runs_with_records": sum(
                1 for item in ordered_runs if item.get("calibration_artifacts", {}).get("has_records")
            ),
            "runs_with_reports": sum(
                1 for item in ordered_runs if item.get("calibration_artifacts", {}).get("report_available")
            ),
            "total_observed_records": sum(
                int(item.get("calibration_artifacts", {}).get("observed_records", 0))
                for item in ordered_runs
            ),
        },
        "external_actor_trend": external_actor_trend,
        "run_summaries": [
            {
                "simulation_id": item["simulation_id"],
                "evaluated_at": item["result_artifact"]["evaluated_at"],
                "packet_lineage_id": item["lineage_chain"]["packet_lineage_id"],
                "result_lineage_id": item["lineage_chain"]["result_lineage_id"],
                "calibration_report_lineage_id": item["lineage_chain"]["calibration_report_lineage_id"],
                "favored_scenario_id": item["result_artifact"]["favored_scenario_id"],
                "overall_confidence": item["result_artifact"]["overall_confidence"],
                "confidence_label": item["result_artifact"]["confidence_label"],
                "observed_records": item["calibration_artifacts"]["observed_records"],
                "external_actor_count": item.get("external_actor_summary", {}).get("unique_actor_count", 0),
                "favored_primary_actor_ids": item.get("external_actor_summary", {}).get(
                    "favored_primary_actor_ids",
                    [],
                ),
            }
            for item in ordered_runs
        ],
    }


def load_run_lineage_index(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Run lineage index JSON document must be an object")
    return data


def _build_run_external_actor_summary(result: SimulationResultPacket) -> dict[str, Any]:
    scenario_breakdown: list[dict[str, Any]] = []
    unique_actor_ids: set[str] = set()

    for item in result.scenario_results:
        assessment = item.external_actor_assessment
        primary_actor_ids = list(assessment.primary_actors) if assessment is not None else []
        unique_actor_ids.update(primary_actor_ids)
        scenario_breakdown.append(
            {
                "scenario_id": item.scenario_id,
                "has_external_actor_assessment": assessment is not None,
                "primary_actor_ids": primary_actor_ids,
                "primary_response_kinds": (
                    [response.response_kind for response in assessment.actor_responses[:3]]
                    if assessment is not None
                    else []
                ),
                "primary_interaction_kinds": (
                    sorted(
                        {
                            event.interaction_kind
                            for cycle in assessment.interaction_cycles
                            for event in cycle.interaction_events
                        }
                    )
                    if assessment is not None
                    else []
                ),
                "relationship_edge_count": (
                    len(assessment.relationship_graph.relationship_edges)
                    if assessment is not None
                    else 0
                ),
                "support_edge_count": (
                    assessment.relationship_graph.support_edge_count
                    if assessment is not None
                    else 0
                ),
                "pressure_edge_count": (
                    assessment.relationship_graph.pressure_edge_count
                    if assessment is not None
                    else 0
                ),
                "highest_centrality_actor_ids": (
                    list(assessment.relationship_graph.highest_centrality_actor_ids)
                    if assessment is not None
                    else []
                ),
            }
        )

    favored = next(
        item for item in result.scenario_results if item.scenario_id == result.comparison.favored_scenario_id
    )
    favored_assessment = favored.external_actor_assessment

    return {
        "has_external_actor_assessment": any(
            item.external_actor_assessment is not None for item in result.scenario_results
        ),
        "scenario_count_with_external_actor_assessment": sum(
            1 for item in result.scenario_results if item.external_actor_assessment is not None
        ),
        "unique_actor_count": len(unique_actor_ids),
        "unique_actor_ids": sorted(unique_actor_ids),
        "favored_scenario_id": favored.scenario_id,
        "favored_primary_actor_ids": (
            list(favored_assessment.primary_actors) if favored_assessment is not None else []
        ),
        "favored_primary_response_kinds": (
            [response.response_kind for response in favored_assessment.actor_responses[:3]]
            if favored_assessment is not None
            else []
        ),
        "favored_primary_interaction_kinds": (
            sorted(
                {
                    event.interaction_kind
                    for cycle in favored_assessment.interaction_cycles
                    for event in cycle.interaction_events
                }
            )
            if favored_assessment is not None
            else []
        ),
        "favored_relationship_edge_count": (
            len(favored_assessment.relationship_graph.relationship_edges) if favored_assessment is not None else 0
        ),
        "favored_support_edge_count": (
            favored_assessment.relationship_graph.support_edge_count if favored_assessment is not None else 0
        ),
        "favored_pressure_edge_count": (
            favored_assessment.relationship_graph.pressure_edge_count if favored_assessment is not None else 0
        ),
        "favored_highest_centrality_actor_ids": (
            list(favored_assessment.relationship_graph.highest_centrality_actor_ids)
            if favored_assessment is not None
            else []
        ),
        "favored_competition_pressure": (
            round(favored_assessment.competition_pressure, 4) if favored_assessment is not None else None
        ),
        "favored_adoption_friction": (
            round(favored_assessment.adoption_friction, 4) if favored_assessment is not None else None
        ),
        "favored_ecosystem_support": (
            round(favored_assessment.ecosystem_support, 4) if favored_assessment is not None else None
        ),
        "favored_ecosystem_volatility": (
            round(favored_assessment.ecosystem_volatility, 4) if favored_assessment is not None else None
        ),
        "scenario_breakdown": scenario_breakdown,
    }


def _build_external_actor_trend(ordered_runs: list[dict[str, Any]]) -> dict[str, Any]:
    runs_with_assessment = [
        item
        for item in ordered_runs
        if item.get("external_actor_summary", {}).get("has_external_actor_assessment")
    ]
    unique_actor_ids = sorted(
        {
            actor_id
            for item in runs_with_assessment
            for actor_id in item.get("external_actor_summary", {}).get("unique_actor_ids", [])
        }
    )
    latest_summary = runs_with_assessment[-1]["external_actor_summary"] if runs_with_assessment else None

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
        "relationship_edge_count_summary": _build_metric_trend_summary(
            [
                item["external_actor_summary"].get("favored_relationship_edge_count")
                for item in runs_with_assessment
            ]
        ),
        "competition_pressure_summary": _build_metric_trend_summary(
            [
                item["external_actor_summary"].get("favored_competition_pressure")
                for item in runs_with_assessment
            ]
        ),
        "adoption_friction_summary": _build_metric_trend_summary(
            [
                item["external_actor_summary"].get("favored_adoption_friction")
                for item in runs_with_assessment
            ]
        ),
        "ecosystem_support_summary": _build_metric_trend_summary(
            [
                item["external_actor_summary"].get("favored_ecosystem_support")
                for item in runs_with_assessment
            ]
        ),
        "ecosystem_volatility_summary": _build_metric_trend_summary(
            [
                item["external_actor_summary"].get("favored_ecosystem_volatility")
                for item in runs_with_assessment
            ]
        ),
    }


def _build_metric_trend_summary(values: list[float | None]) -> dict[str, Any]:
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
