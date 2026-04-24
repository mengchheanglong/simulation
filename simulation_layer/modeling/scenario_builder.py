"""Scenario and packet normalization helpers for Simulation Layer v0."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Mapping, Sequence

from ..contracts import (
    Assumption,
    GoalPacket,
    KernelSnapshotPacket,
    LineageRecord,
    RunMetadata,
    ScenarioPacket,
    ScoringFramework,
    SimulationPacket,
)


DEFAULT_RESOURCE_PROFILE = {
    "operator_load": "medium",
    "cash_requirement": "medium",
    "coordination_complexity": "medium",
}


@dataclass(slots=True)
class CandidatePlanInput:
    """Raw bounded candidate input before canonical ScenarioPacket normalization."""

    name: str
    hypothesis: str
    plan_outline: str | Sequence[str]
    assumptions: Sequence[Assumption | Mapping[str, Any]]
    resource_profile: Mapping[str, Any] | None = None
    role_focus: Sequence[str] | None = None
    environment_focus: Sequence[str] | None = None
    scenario_id: str | None = None
    time_horizon: str | None = None
    source_candidate_ref: str | None = None


def assumption_input_to_assumption(value: Assumption | Mapping[str, Any]) -> Assumption:
    if isinstance(value, Assumption):
        return value
    if not isinstance(value, Mapping):
        raise TypeError("assumption inputs must be Assumption objects or mappings")
    return Assumption(
        assumption_id=str(value["assumption_id"]),
        statement=str(value["statement"]),
        type=str(value["type"]),
        confidence=float(value["confidence"]),
        sensitivity=str(value["sensitivity"]),
        source_ref=value.get("source_ref"),
        source_type=value.get("source_type"),
    )


def normalize_plan_outline(value: str | Sequence[str]) -> list[str]:
    if isinstance(value, str):
        items = value.splitlines()
    elif isinstance(value, Sequence):
        items = list(value)
    else:
        raise TypeError("plan_outline must be a string or sequence of strings")
    normalized = [str(item).strip() for item in items if str(item).strip()]
    if not normalized:
        raise ValueError("plan_outline must contain at least one non-empty step")
    return normalized


def normalize_resource_profile(value: Mapping[str, Any] | None) -> dict[str, Any]:
    normalized = dict(DEFAULT_RESOURCE_PROFILE)
    if value:
        normalized.update(dict(value))
    return normalized


def normalize_role_focus(value: Sequence[str] | None) -> list[str]:
    if value is None:
        return []
    normalized = [str(item).strip() for item in value if str(item).strip()]
    return list(dict.fromkeys(normalized))


def normalize_environment_focus(value: Sequence[str] | None) -> list[str]:
    if value is None:
        return []
    normalized = [str(item).strip() for item in value if str(item).strip()]
    return list(dict.fromkeys(normalized))


def canonicalize_scenario_id(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")
    if not slug:
        raise ValueError("scenario name must contain at least one alphanumeric character")
    return f"scenario_{slug}"


def normalize_candidate_plan(
    candidate: CandidatePlanInput,
    *,
    default_time_horizon: str,
    scenario_id: str | None = None,
) -> ScenarioPacket:
    packet = ScenarioPacket(
        scenario_id=scenario_id or candidate.scenario_id or canonicalize_scenario_id(candidate.name),
        name=candidate.name.strip(),
        hypothesis=candidate.hypothesis.strip(),
        plan_outline=normalize_plan_outline(candidate.plan_outline),
        assumptions=[assumption_input_to_assumption(item) for item in candidate.assumptions],
        time_horizon=(candidate.time_horizon or default_time_horizon).strip(),
        resource_profile=normalize_resource_profile(candidate.resource_profile),
        role_focus=normalize_role_focus(candidate.role_focus),
        environment_focus=normalize_environment_focus(candidate.environment_focus),
        source_candidate_ref=(
            candidate.source_candidate_ref
            or candidate.scenario_id
            or scenario_id
            or canonicalize_scenario_id(candidate.name)
        ),
    )
    packet.validate()
    return packet


def build_scenarios(
    candidates: Sequence[CandidatePlanInput],
    *,
    default_time_horizon: str,
) -> list[ScenarioPacket]:
    scenarios: list[ScenarioPacket] = []
    seen_ids: dict[str, int] = {}
    for candidate in candidates:
        base_id = candidate.scenario_id or canonicalize_scenario_id(candidate.name)
        occurrence = seen_ids.get(base_id, 0)
        seen_ids[base_id] = occurrence + 1
        scenario_id = base_id if occurrence == 0 else f"{base_id}_{occurrence + 1}"
        scenarios.append(
            normalize_candidate_plan(
                candidate,
                default_time_horizon=default_time_horizon,
                scenario_id=scenario_id,
            )
        )
    return scenarios


def build_simulation_packet_from_candidates(
    *,
    schema_version: str,
    simulation_id: str,
    decision_question: str,
    goal: GoalPacket,
    kernel_snapshot: KernelSnapshotPacket,
    candidate_plans: Sequence[CandidatePlanInput],
    scoring_framework: ScoringFramework,
    shared_assumptions: Sequence[Assumption],
    requested_by: str,
    run_metadata: RunMetadata,
    lineage: LineageRecord,
) -> SimulationPacket:
    packet = SimulationPacket(
        schema_version=schema_version,
        simulation_id=simulation_id,
        decision_question=decision_question,
        goal=goal,
        kernel_snapshot=kernel_snapshot,
        scenarios=build_scenarios(candidate_plans, default_time_horizon=goal.time_horizon),
        scoring_framework=scoring_framework,
        shared_assumptions=list(shared_assumptions),
        requested_by=requested_by,
        run_metadata=run_metadata,
        lineage=lineage,
    )
    packet.validate()
    return packet
