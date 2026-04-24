"""Builders for bounded world runtime seed packets and preparation artifacts."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def normalize_cycle_limit(cycle_limit: int) -> int:
    """Normalize and validate the bounded world-runtime cycle limit."""

    normalized = int(cycle_limit)
    if normalized < 1:
        raise ValueError("cycle_limit must be >= 1")
    return normalized


def build_world_runtime_seed_packet(
    bundle: dict[str, Any],
    *,
    cycle_limit: int = 3,
    runtime_budget: str = "bounded_small",
    stress_note: str | None = None,
    generated_at: str | None = None,
    source_bundle_ref: str | None = None,
) -> dict[str, Any]:
    """Translate a Mission Control bundle into a bounded world-runtime seed packet."""

    normalized_cycle_limit = normalize_cycle_limit(cycle_limit)
    favored = bundle["decision_summary"]
    external_actor_assessment = favored.get("external_actor_assessment")
    interventions = build_world_runtime_interventions(bundle)
    activation_sets = build_world_runtime_activation_sets(
        external_actor_assessment=external_actor_assessment,
        interventions=interventions,
        cycle_limit=normalized_cycle_limit,
    )
    return {
        "schema_version": "world.v0.seed_packet.1",
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "simulation_id": bundle["simulation_id"],
        "goal_id": bundle["bundle_metadata"]["goal_id"],
        "decision_question": bundle["bundle_metadata"]["decision_question"],
        "favored_scenario_id": favored["favored_scenario_id"],
        "runtime_budget": runtime_budget,
        "cycle_limit": normalized_cycle_limit,
        "stress_note": stress_note,
        "runtime_mode": "bounded_counterfactual",
        "source_artifacts": {
            "source_bundle_ref": source_bundle_ref,
            "source_bundle_schema_version": bundle["schema_version"],
            "packet_lineage_id": bundle["lineage"]["packet_lineage_id"],
            "result_lineage_id": bundle["lineage"]["result_lineage_id"],
        },
        "interventions": interventions,
        "activation_sets": activation_sets,
        "seed_state": {
            "recommended_validation_step": dict(favored["recommended_validation_step"]),
            "missing_information": list(favored["missing_information"]),
            "branch_watchpoints": list(favored["branch_watchpoints"]),
            "assumption_summary": {
                "high_sensitivity_assumption_count": bundle["assumption_summary"]["high_sensitivity_assumption_count"],
                "top_high_sensitivity_assumption_ids": [
                    item["assumption_id"]
                    for item in bundle["assumption_summary"]["high_sensitivity_assumptions"][:3]
                ],
            },
            "external_actor_summary": (
                {
                    "primary_actors": list(external_actor_assessment["primary_actors"]),
                    "competition_pressure": external_actor_assessment["competition_pressure"],
                    "adoption_friction": external_actor_assessment["adoption_friction"],
                    "ecosystem_support": external_actor_assessment["ecosystem_support"],
                    "ecosystem_volatility": external_actor_assessment["ecosystem_volatility"],
                    "interaction_cycle_kinds": list(external_actor_assessment["interaction_cycle_kinds"]),
                }
                if external_actor_assessment is not None
                else None
            ),
        },
    }


def build_world_runtime_preparation(
    bundle: dict[str, Any],
    *,
    cycle_limit: int = 3,
    runtime_budget: str = "bounded_small",
    stress_note: str | None = None,
    generated_at: str | None = None,
    source_bundle_ref: str | None = None,
) -> dict[str, Any]:
    """Build a reviewable preparation artifact before generating a world runtime seed."""

    normalized_cycle_limit = normalize_cycle_limit(cycle_limit)
    decision_summary = bundle["decision_summary"]
    external_actor_assessment = decision_summary.get("external_actor_assessment")
    interventions = build_world_runtime_interventions(bundle)
    activation_sets = build_world_runtime_activation_sets(
        external_actor_assessment=external_actor_assessment,
        interventions=interventions,
        cycle_limit=normalized_cycle_limit,
    )
    return {
        "schema_version": "world.v0.preparation.1",
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "simulation_id": bundle["simulation_id"],
        "favored_scenario_id": decision_summary["favored_scenario_id"],
        "runtime_budget": runtime_budget,
        "cycle_limit": normalized_cycle_limit,
        "stress_note": stress_note,
        "source_bundle_ref": source_bundle_ref,
        "preparation_summary": {
            "recommended_validation_step_name": decision_summary["recommended_validation_step"]["name"],
            "intervention_count": len(interventions),
            "activation_cycle_count": len(activation_sets),
            "has_external_actor_activation": bool(
                external_actor_assessment is not None and external_actor_assessment.get("primary_actors")
            ),
            "branch_watchpoint_count": len(decision_summary["branch_watchpoints"]),
        },
        "interventions": interventions,
        "activation_sets": activation_sets,
    }


def build_world_runtime_interventions(bundle: dict[str, Any]) -> list[dict[str, Any]]:
    """Build a bounded intervention set from bundle-visible operator signals."""

    decision_summary = bundle["decision_summary"]
    interventions: list[dict[str, Any]] = []

    for index, watchpoint in enumerate(decision_summary["branch_watchpoints"][:2], start=1):
        interventions.append(
            {
                "intervention_id": f"watchpoint_intervention_{index}",
                "intervention_kind": "watchpoint_probe",
                "trigger_source": watchpoint["step_id"],
                "target_actor_ids": [],
                "intensity": round(min(10.0, float(watchpoint["projected_risk"])), 4),
                "expected_effect": "reduce_watchpoint_pressure",
                "notes": [watchpoint["recommended_adjustment"]],
            }
        )

    external_actor_assessment = decision_summary.get("external_actor_assessment")
    if external_actor_assessment is not None and external_actor_assessment.get("primary_actors"):
        interventions.append(
            {
                "intervention_id": "external_actor_signal_probe",
                "intervention_kind": "actor_signal_probe",
                "trigger_source": "external_actor_assessment",
                "target_actor_ids": list(external_actor_assessment["primary_actors"][:3]),
                "intensity": round(
                    min(
                        10.0,
                        float(external_actor_assessment["competition_pressure"])
                        + float(external_actor_assessment["adoption_friction"]),
                    ),
                    4,
                ),
                "expected_effect": "surface_external_actor_signal",
                "notes": [
                    "Probe copied-state actor pressure before assuming the sandbox path is stable.",
                ],
            }
        )

    interventions.append(
        {
            "intervention_id": "validation_step_focus",
            "intervention_kind": "validation_focus",
            "trigger_source": "recommended_validation_step",
            "target_actor_ids": [],
            "intensity": 4.0,
            "expected_effect": "increase_learning_signal",
            "notes": [decision_summary["recommended_validation_step"]["why_this_next"]],
        }
    )
    return interventions


def build_world_runtime_activation_sets(
    *,
    external_actor_assessment: dict[str, Any] | None,
    interventions: list[dict[str, Any]],
    cycle_limit: int,
) -> list[dict[str, Any]]:
    """Build bounded activation windows for runtime cycles."""

    primary_actor_ids = (
        list(external_actor_assessment.get("primary_actors", []))
        if external_actor_assessment is not None
        else []
    )
    activation_sets: list[dict[str, Any]] = []
    for cycle_index in range(1, cycle_limit + 1):
        activation_sets.append(
            {
                "cycle_index": cycle_index,
                "active_actor_ids": primary_actor_ids[: max(1, min(len(primary_actor_ids), cycle_index))],
                "applied_intervention_ids": [
                    intervention["intervention_id"]
                    for intervention in interventions
                    if cycle_index == 1
                    or intervention["intervention_kind"] != "watchpoint_probe"
                    or cycle_index <= 2
                ],
                "activation_reason": (
                    "Front-load signal-gathering interventions."
                    if cycle_index == 1
                    else "Keep bounded follow-up interventions active while the sandbox remains uncertain."
                ),
            }
        )
    return activation_sets


def build_world_runtime_run_state(
    *,
    seed_packet: dict[str, Any],
    outputs: dict[str, dict[str, Any]],
    preparation_ref: str | None = None,
    seed_ref: str | None = None,
) -> dict[str, Any]:
    """Build a compact world runtime run-state manifest."""

    summary = outputs["world_runtime_summary.json"]
    report = outputs["world_runtime_report.json"]
    return {
        "schema_version": "world.v0.run_state.1",
        "simulation_id": seed_packet["simulation_id"],
        "favored_scenario_id": seed_packet["favored_scenario_id"],
        "status": "completed",
        "runtime_budget": seed_packet["runtime_budget"],
        "cycle_limit": seed_packet["cycle_limit"],
        "preparation_ref": preparation_ref,
        "seed_ref": seed_ref,
        "output_files": [
            "world_runtime_summary.json",
            "world_runtime_report.json",
        ],
        "summary": {
            "dominant_runtime_signal": summary["dominant_runtime_signal"],
            "cycle_count": summary["cycle_count"],
            "intervention_count": len(seed_packet.get("interventions", [])),
            "latest_event_kinds": list(report["report_summary"].get("latest_event_kinds", [])),
        },
    }
