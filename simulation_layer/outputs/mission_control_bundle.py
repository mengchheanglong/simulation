"""Mission Control bundle assembly helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..calibration.analysis import build_calibration_report
from ..calibration import build_pending_calibration_records
from ..contracts import Assumption, CalibrationRecord, SimulationPacket, SimulationResultPacket
from ..io.serde import load_calibration_records, load_simulation_packet, load_simulation_result
from .mission_control_comparison import _assumption_entry
from .reports import (
    build_calibration_follow_up_view,
    build_compact_result_report,
    build_decision_summary_view,
    build_operator_brief,
    build_risk_review_view,
)
from .run_history import build_run_lineage_index

def build_mission_control_bundle(
    packet: SimulationPacket,
    result: SimulationResultPacket,
    *,
    calibration_records: list[CalibrationRecord] | None = None,
    calibration_report: dict[str, Any] | None = None,
    compact_report: dict[str, Any] | None = None,
    decision_summary: dict[str, Any] | None = None,
    risk_review: dict[str, Any] | None = None,
    calibration_follow_up: dict[str, Any] | None = None,
    run_lineage_index: dict[str, Any] | None = None,
    artifact_inventory: dict[str, Any] | None = None,
    primary_brief: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a single Mission Control-ready bundle from run artifacts."""

    packet.validate()
    result.validate_against_packet(packet)

    records = calibration_records or []
    for record in records:
        record.validate()

    compact = compact_report or build_compact_result_report(result)
    decision = decision_summary or build_decision_summary_view(result)
    risk = risk_review or build_risk_review_view(result)

    report = calibration_report
    if report is None and records:
        report = build_calibration_report(records)

    follow_up = calibration_follow_up
    if follow_up is None and report is not None:
        follow_up = build_calibration_follow_up_view(report)

    brief = primary_brief or build_operator_brief(packet, result)

    index = run_lineage_index or build_run_lineage_index(
        packet,
        result,
        calibration_records=records if records else None,
        calibration_report=report,
    )

    inventory = artifact_inventory or {
        "has_packet": True,
        "has_result": True,
        "has_operator_brief": True,
        "has_compact_report": True,
        "has_decision_summary": True,
        "has_risk_review": True,
        "has_run_lineage_index": True,
        "has_calibration_records": bool(records),
        "has_calibration_report": report is not None,
        "has_calibration_follow_up": follow_up is not None,
    }

    return {
        "schema_version": "sim.v0.mission_control_bundle.1",
        "simulation_id": packet.simulation_id,
        "bundle_metadata": {
            "goal_id": packet.goal.goal_id,
            "goal_statement": packet.goal.goal_statement,
            "decision_question": packet.decision_question,
            "time_horizon": packet.goal.time_horizon,
            "packet_created_at": packet.run_metadata.created_at,
            "result_evaluated_at": result.evaluated_at,
        },
        "lineage": {
            "packet_lineage_id": packet.lineage.lineage_id,
            "result_lineage_id": result.lineage.lineage_id,
            "calibration_report_lineage_id": (
                report.get("lineage", {}).get("lineage_id")
                if report is not None
                else None
            ),
        },
        "artifact_inventory": inventory,
        "primary_brief": brief,
        "assumption_summary": build_bundle_assumption_summary(packet),
        "external_actor_summary": build_bundle_external_actor_summary(result),
        "compact_report": compact,
        "decision_summary": decision,
        "risk_review": risk,
        "calibration_follow_up": follow_up,
        "run_lineage_index": index,
    }

def build_mission_control_bundle_from_run_directory(
    run_dir: str | Path,
    *,
    packet_path: str | Path,
) -> dict[str, Any]:
    """Build a Mission Control bundle from a run output directory and packet path."""

    root = Path(run_dir)
    packet = load_simulation_packet(packet_path)
    result = load_simulation_result(root / "simulation_result.json")

    compact_report = _load_json_if_exists(root / "compact_report.json")
    decision_summary = _load_json_if_exists(root / "decision_summary.json")
    risk_review = _load_json_if_exists(root / "risk_review.json")
    run_lineage_index = _load_json_if_exists(root / "run_lineage_index.json")

    calibration_records: list[CalibrationRecord] | None = None
    calibration_report = _load_json_if_exists(root / "calibration_report.json")
    calibration_follow_up = _load_json_if_exists(root / "calibration_follow_up.json")

    if (root / "updated_calibration_records.json").exists():
        calibration_records = load_calibration_records(root / "updated_calibration_records.json")
    elif (root / "calibration_records.json").exists():
        calibration_records = load_calibration_records(root / "calibration_records.json")
    elif calibration_report is None and (root / "simulation_result.json").exists():
        calibration_records = build_pending_calibration_records(result)

    inventory = {
        "has_packet": True,
        "has_result": (root / "simulation_result.json").exists(),
        "has_operator_brief": (root / "operator_brief.json").exists(),
        "has_compact_report": compact_report is not None,
        "has_decision_summary": decision_summary is not None,
        "has_risk_review": risk_review is not None,
        "has_run_lineage_index": run_lineage_index is not None,
        "has_calibration_records": calibration_records is not None,
        "has_calibration_report": calibration_report is not None,
        "has_calibration_follow_up": calibration_follow_up is not None,
    }

    return build_mission_control_bundle(
        packet,
        result,
        calibration_records=calibration_records,
        calibration_report=calibration_report,
        compact_report=compact_report,
        decision_summary=decision_summary,
        risk_review=risk_review,
        calibration_follow_up=calibration_follow_up,
        run_lineage_index=run_lineage_index,
        artifact_inventory=inventory,
        primary_brief=_load_json_if_exists(root / "operator_brief.json"),
    )

def load_mission_control_bundle(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Mission Control bundle JSON document must be an object")
    return data

def build_bundle_assumption_summary(packet: SimulationPacket) -> dict[str, Any]:
    """Build a compact assumption summary for Mission Control bundle comparison."""

    shared_entries = [
        _assumption_entry(
            assumption,
            scope="shared",
            scenario_id=None,
        )
        for assumption in packet.shared_assumptions
    ]
    scenario_entries = [
        _assumption_entry(
            assumption,
            scope="scenario",
            scenario_id=scenario.scenario_id,
        )
        for scenario in packet.scenarios
        for assumption in scenario.assumptions
    ]
    all_entries = shared_entries + scenario_entries
    high_sensitivity_entries = [
        entry for entry in all_entries if entry["sensitivity"] == "high"
    ]
    scenario_breakdown = [
        {
            "scenario_id": scenario.scenario_id,
            "assumption_count": len(scenario.assumptions),
            "high_sensitivity_assumption_count": sum(
                1 for assumption in scenario.assumptions if assumption.sensitivity == "high"
            ),
        }
        for scenario in packet.scenarios
    ]

    return {
        "shared_assumption_count": len(shared_entries),
        "scenario_assumption_count": len(scenario_entries),
        "total_assumption_count": len(all_entries),
        "high_sensitivity_assumption_count": len(high_sensitivity_entries),
        "scenario_breakdown": scenario_breakdown,
        "high_sensitivity_assumptions": high_sensitivity_entries,
    }

def build_bundle_external_actor_summary(result: SimulationResultPacket) -> dict[str, Any]:
    """Build a compact external-actor summary from result-contained scenario assessments."""

    scenario_summaries = []
    all_actor_ids: set[str] = set()
    for item in result.scenario_results:
        assessment = item.external_actor_assessment
        actor_ids = list(assessment.primary_actors) if assessment is not None else []
        all_actor_ids.update(actor_ids)
        scenario_summaries.append(
            {
                "scenario_id": item.scenario_id,
                "has_external_actor_assessment": assessment is not None,
                "primary_actor_ids": actor_ids,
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
                "relationship_kinds": (
                    sorted({edge.relationship_kind for edge in assessment.relationship_graph.relationship_edges})
                    if assessment is not None
                    else []
                ),
                "competition_pressure": assessment.competition_pressure if assessment is not None else 0.0,
                "adoption_friction": assessment.adoption_friction if assessment is not None else 0.0,
                "ecosystem_support": assessment.ecosystem_support if assessment is not None else 0.0,
                "ecosystem_volatility": assessment.ecosystem_volatility if assessment is not None else 0.0,
            }
        )

    favored = result.scenario_results[0]
    favored_assessment = favored.external_actor_assessment

    return {
        "scenario_count_with_external_actor_assessment": sum(
            1 for item in result.scenario_results if item.external_actor_assessment is not None
        ),
        "unique_actor_count": len(all_actor_ids),
        "unique_actor_ids": sorted(all_actor_ids),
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
        "favored_relationship_kinds": (
            sorted({edge.relationship_kind for edge in favored_assessment.relationship_graph.relationship_edges})
            if favored_assessment is not None
            else []
        ),
        "favored_competition_pressure": (
            favored_assessment.competition_pressure if favored_assessment is not None else 0.0
        ),
        "favored_adoption_friction": (
            favored_assessment.adoption_friction if favored_assessment is not None else 0.0
        ),
        "favored_ecosystem_support": (
            favored_assessment.ecosystem_support if favored_assessment is not None else 0.0
        ),
        "favored_ecosystem_volatility": (
            favored_assessment.ecosystem_volatility if favored_assessment is not None else 0.0
        ),
        "scenario_breakdown": scenario_summaries,
    }

def _load_json_if_exists(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a top-level JSON object")
    return data

