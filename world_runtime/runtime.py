"""Deterministic bounded starter runtime for world_runtime."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .builder import normalize_cycle_limit


def run_world_runtime(seed_packet: dict[str, Any], *, generated_at: str | None = None) -> dict[str, dict[str, Any]]:
    """Run a bounded starter world-runtime over a fixed number of cycles."""

    cycle_limit = normalize_cycle_limit(seed_packet["cycle_limit"])
    missing_information = list(seed_packet["seed_state"]["missing_information"])
    watchpoints = list(seed_packet["seed_state"]["branch_watchpoints"])
    external_actor_summary = seed_packet["seed_state"].get("external_actor_summary")
    interventions = list(seed_packet.get("interventions", []))
    activation_sets = {item["cycle_index"]: item for item in seed_packet.get("activation_sets", [])}

    cycle_summaries: list[dict[str, Any]] = []
    uncertainty_pressure = float(len(missing_information))
    watchpoint_pressure = float(len(watchpoints))
    ecosystem_pressure = 0.0
    if external_actor_summary is not None:
        ecosystem_pressure = float(external_actor_summary["competition_pressure"]) + float(
            external_actor_summary["adoption_friction"]
        )

    for cycle_index in range(1, cycle_limit + 1):
        activation = activation_sets.get(
            cycle_index,
            {
                "active_actor_ids": [],
                "applied_intervention_ids": [],
                "activation_reason": "No explicit activation set was provided.",
            },
        )
        applied_interventions = [
            intervention
            for intervention in interventions
            if intervention["intervention_id"] in set(activation["applied_intervention_ids"])
        ]
        learning_boost = round(
            sum(0.08 for intervention in applied_interventions if intervention["expected_effect"] == "increase_learning_signal"),
            4,
        )
        watchpoint_relief = round(
            sum(0.12 for intervention in applied_interventions if intervention["expected_effect"] == "reduce_watchpoint_pressure"),
            4,
        )
        actor_probe_shift = round(
            sum(0.15 for intervention in applied_interventions if intervention["expected_effect"] == "surface_external_actor_signal"),
            4,
        )
        uncertainty_pressure = max(0.0, round(uncertainty_pressure - 0.5, 4))
        watchpoint_pressure = max(0.0, round(watchpoint_pressure - 0.2 - watchpoint_relief, 4))
        ecosystem_pressure = max(0.0, round(ecosystem_pressure - 0.3 + actor_probe_shift, 4))
        effective_uncertainty = max(0.0, round(uncertainty_pressure - learning_boost, 4))
        event_summaries = _build_cycle_event_summaries(applied_interventions, activation["active_actor_ids"])
        cycle_summaries.append(
            {
                "cycle_index": cycle_index,
                "uncertainty_pressure": effective_uncertainty,
                "watchpoint_pressure": watchpoint_pressure,
                "ecosystem_pressure": ecosystem_pressure,
                "activated_actor_ids": list(activation["active_actor_ids"]),
                "applied_intervention_ids": list(activation["applied_intervention_ids"]),
                "activation_reason": activation["activation_reason"],
                "event_summaries": event_summaries,
                "dominant_signal": (
                    "external_actor_pressure"
                    if ecosystem_pressure >= max(effective_uncertainty, watchpoint_pressure)
                    else "missing_information"
                    if effective_uncertainty >= watchpoint_pressure
                    else "branch_watchpoint"
                ),
            }
        )

    summary = {
        "schema_version": "world.v0.summary.1",
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "simulation_id": seed_packet["simulation_id"],
        "favored_scenario_id": seed_packet["favored_scenario_id"],
        "cycle_count": cycle_limit,
        "runtime_budget": seed_packet["runtime_budget"],
        "runtime_mode": seed_packet.get("runtime_mode", "bounded_counterfactual"),
        "dominant_runtime_signal": cycle_summaries[-1]["dominant_signal"] if cycle_summaries else "unavailable",
        "final_uncertainty_pressure": cycle_summaries[-1]["uncertainty_pressure"] if cycle_summaries else 0.0,
        "final_watchpoint_pressure": cycle_summaries[-1]["watchpoint_pressure"] if cycle_summaries else 0.0,
        "final_ecosystem_pressure": cycle_summaries[-1]["ecosystem_pressure"] if cycle_summaries else 0.0,
        "intervention_count": len(interventions),
        "cycle_summaries": cycle_summaries,
    }
    report = {
        "schema_version": "world.v0.report.1",
        "generated_at": summary["generated_at"],
        "simulation_id": seed_packet["simulation_id"],
        "favored_scenario_id": seed_packet["favored_scenario_id"],
        "runtime_budget": seed_packet["runtime_budget"],
        "report_summary": {
            "dominant_runtime_signal": summary["dominant_runtime_signal"],
            "cycle_count": cycle_limit,
            "stress_note": seed_packet.get("stress_note"),
            "runtime_mode": summary["runtime_mode"],
            "intervention_count": len(interventions),
            "latest_event_kinds": sorted(
                {
                    event["event_kind"]
                    for event in (cycle_summaries[-1]["event_summaries"] if cycle_summaries else [])
                }
            ),
        },
        "key_runtime_observations": [
            (
                "Uncertainty pressure remains the main sandbox signal."
                if summary["dominant_runtime_signal"] == "missing_information"
                else "Branch watchpoints dominate the sandbox runtime."
                if summary["dominant_runtime_signal"] == "branch_watchpoint"
                else "External actor pressure dominates the sandbox runtime."
            ),
            f"Cycle limit remained bounded at {cycle_limit}.",
            "This report is sandbox-only and does not imply live execution.",
        ],
    }
    return {
        "world_runtime_summary.json": summary,
        "world_runtime_report.json": report,
    }


def _build_cycle_event_summaries(
    applied_interventions: list[dict[str, Any]],
    active_actor_ids: list[str],
) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    if active_actor_ids:
        events.append(
            {
                "event_kind": "actor_activation",
                "label": "Activate copied-state actors",
                "details": f"Activated actors: {', '.join(active_actor_ids)}.",
            }
        )
    for intervention in applied_interventions:
        events.append(
            {
                "event_kind": intervention["intervention_kind"],
                "label": intervention["intervention_id"],
                "details": intervention["expected_effect"],
            }
        )
    if not events:
        events.append(
            {
                "event_kind": "idle_cycle",
                "label": "No explicit interventions",
                "details": "The cycle remained bounded and passive.",
            }
        )
    return events
