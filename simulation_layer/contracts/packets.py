"""Input packet contracts for the Simulation Layer."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
from typing import Any, Mapping

from .common import *  # noqa: F401,F403

@dataclass(slots=True)
class RoleProjection:
    role_id: str
    role_label: str
    responsibility: str
    current_load: str
    capacity: str
    coordination_mode: str
    review_authority: bool
    confidence: float

    def validate(self) -> None:
        _require_non_empty_string("role_id", self.role_id)
        _require_non_empty_string("role_label", self.role_label)
        _require_non_empty_string("responsibility", self.responsibility)
        if self.current_load not in ALLOWED_LOAD_LEVELS:
            raise ValueError(f"current_load must be one of {sorted(ALLOWED_LOAD_LEVELS)}")
        if self.capacity not in ALLOWED_LOAD_LEVELS:
            raise ValueError(f"capacity must be one of {sorted(ALLOWED_LOAD_LEVELS)}")
        if self.coordination_mode not in ALLOWED_COORDINATION_MODES:
            raise ValueError(f"coordination_mode must be one of {sorted(ALLOWED_COORDINATION_MODES)}")
        if not isinstance(self.review_authority, bool):
            raise ValueError("review_authority must be a boolean")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("role projection confidence must be between 0.0 and 1.0")

@dataclass(slots=True)
class EnvironmentFactor:
    factor_id: str
    label: str
    category: str
    state: str
    impact_level: str
    confidence: float
    notes: list[str] = field(default_factory=list)

    def validate(self) -> None:
        _require_non_empty_string("factor_id", self.factor_id)
        _require_non_empty_string("label", self.label)
        _require_non_empty_string("category", self.category)
        _require_non_empty_string("state", self.state)
        if self.impact_level not in ALLOWED_ENV_IMPACT_LEVELS:
            raise ValueError(f"impact_level must be one of {sorted(ALLOWED_ENV_IMPACT_LEVELS)}")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("environment factor confidence must be between 0.0 and 1.0")
        if not isinstance(self.notes, list):
            raise ValueError("environment factor notes must be a list")

@dataclass(slots=True)
class ExternalActorProjection:
    actor_id: str
    actor_label: str
    actor_type: str
    stance: str
    influence_level: str
    responsiveness: str
    notes: list[str] = field(default_factory=list)

    def validate(self) -> None:
        _require_non_empty_string("actor_id", self.actor_id)
        _require_non_empty_string("actor_label", self.actor_label)
        if self.actor_type not in ALLOWED_EXTERNAL_ACTOR_TYPES:
            raise ValueError(f"actor_type must be one of {sorted(ALLOWED_EXTERNAL_ACTOR_TYPES)}")
        if self.stance not in ALLOWED_EXTERNAL_ACTOR_STANCES:
            raise ValueError(f"stance must be one of {sorted(ALLOWED_EXTERNAL_ACTOR_STANCES)}")
        if self.influence_level not in ALLOWED_LOAD_LEVELS:
            raise ValueError(f"influence_level must be one of {sorted(ALLOWED_LOAD_LEVELS)}")
        if self.responsiveness not in ALLOWED_LOAD_LEVELS:
            raise ValueError(f"responsiveness must be one of {sorted(ALLOWED_LOAD_LEVELS)}")
        if not isinstance(self.notes, list):
            raise ValueError("external actor notes must be a list")

@dataclass(slots=True)
class ExternalActorRelationshipEdge:
    source_actor_id: str
    target_actor_id: str
    relationship_kind: str
    strength: float
    notes: list[str] = field(default_factory=list)

    def validate(self) -> None:
        _require_non_empty_string("source_actor_id", self.source_actor_id)
        _require_non_empty_string("target_actor_id", self.target_actor_id)
        if self.source_actor_id == self.target_actor_id:
            raise ValueError("external actor relationship edges must connect two distinct actors")
        if self.relationship_kind not in ALLOWED_ACTOR_RELATIONSHIP_KINDS:
            raise ValueError(
                f"relationship_kind must be one of {sorted(ALLOWED_ACTOR_RELATIONSHIP_KINDS)}"
            )
        if not 0.0 <= self.strength <= 10.0:
            raise ValueError("external actor relationship strength must be between 0.0 and 10.0")
        if not isinstance(self.notes, list):
            raise ValueError("external actor relationship notes must be a list")

@dataclass(slots=True)
class GoalPacket:
    goal_id: str
    goal_statement: str
    why_now: str
    constraints: list[str]
    success_criteria: list[str]
    time_horizon: str
    adoption_target: str | None = None
    goal_owner: str | None = None
    source_ref: str | None = None

    def validate(self) -> None:
        _require_non_empty_string("goal_id", self.goal_id)
        _require_non_empty_string("goal_statement", self.goal_statement)
        _require_non_empty_string("why_now", self.why_now)
        _require_non_empty_list("constraints", self.constraints)
        _require_non_empty_list("success_criteria", self.success_criteria)
        _require_non_empty_string("time_horizon", self.time_horizon)

@dataclass(slots=True)
class KernelSnapshotPacket:
    snapshot_id: str
    captured_at: str
    copied_state_source: str
    system_status_summary: str
    org_state: dict[str, Any]
    active_capabilities: list[str]
    current_bottlenecks: list[str]
    review_pressure: str
    candidate_plan_refs: list[str]
    role_projections: list[RoleProjection] = field(default_factory=list)
    environment_factors: list[EnvironmentFactor] = field(default_factory=list)
    external_actor_projections: list[ExternalActorProjection] = field(default_factory=list)
    external_actor_relationships: list[ExternalActorRelationshipEdge] = field(default_factory=list)
    source_ref: str | None = None

    def validate(self) -> None:
        _require_non_empty_string("snapshot_id", self.snapshot_id)
        _validate_iso_timestamp("captured_at", self.captured_at)
        _require_non_empty_string("copied_state_source", self.copied_state_source)
        _require_non_empty_string("system_status_summary", self.system_status_summary)
        if not isinstance(self.org_state, dict) or not self.org_state:
            raise ValueError("org_state must be a non-empty mapping")
        if not isinstance(self.active_capabilities, list):
            raise ValueError("active_capabilities must be a list")
        if not isinstance(self.current_bottlenecks, list):
            raise ValueError("current_bottlenecks must be a list")
        _require_non_empty_string("review_pressure", self.review_pressure)
        if not isinstance(self.candidate_plan_refs, list):
            raise ValueError("candidate_plan_refs must be a list")
        if not isinstance(self.role_projections, list):
            raise ValueError("role_projections must be a list")
        seen_role_ids: set[str] = set()
        for role in self.role_projections:
            role.validate()
            if role.role_id in seen_role_ids:
                raise ValueError("role_projections role_id values must be unique")
            seen_role_ids.add(role.role_id)
        if not isinstance(self.environment_factors, list):
            raise ValueError("environment_factors must be a list")
        seen_factor_ids: set[str] = set()
        for factor in self.environment_factors:
            factor.validate()
            if factor.factor_id in seen_factor_ids:
                raise ValueError("environment_factors factor_id values must be unique")
            seen_factor_ids.add(factor.factor_id)
        if not isinstance(self.external_actor_projections, list):
            raise ValueError("external_actor_projections must be a list")
        seen_actor_ids: set[str] = set()
        for actor in self.external_actor_projections:
            actor.validate()
            if actor.actor_id in seen_actor_ids:
                raise ValueError("external_actor_projections actor_id values must be unique")
            seen_actor_ids.add(actor.actor_id)
        if not isinstance(self.external_actor_relationships, list):
            raise ValueError("external_actor_relationships must be a list")
        seen_relationship_keys: set[tuple[str, str]] = set()
        for edge in self.external_actor_relationships:
            edge.validate()
            if edge.source_actor_id not in seen_actor_ids or edge.target_actor_id not in seen_actor_ids:
                raise ValueError(
                    "external_actor_relationships must reference actor_id values from external_actor_projections"
                )
            edge_key = tuple(sorted((edge.source_actor_id, edge.target_actor_id)))
            if edge_key in seen_relationship_keys:
                raise ValueError("external_actor_relationships must be unique per actor pair")
            seen_relationship_keys.add(edge_key)

@dataclass(slots=True)
class ScenarioPacket:
    scenario_id: str
    name: str
    hypothesis: str
    plan_outline: list[str]
    assumptions: list[Assumption]
    time_horizon: str
    resource_profile: dict[str, Any]
    role_focus: list[str] = field(default_factory=list)
    environment_focus: list[str] = field(default_factory=list)
    source_candidate_ref: str | None = None

    def validate(self) -> None:
        _require_non_empty_string("scenario_id", self.scenario_id)
        _require_non_empty_string("name", self.name)
        _require_non_empty_string("hypothesis", self.hypothesis)
        _require_non_empty_list("plan_outline", self.plan_outline)
        _require_non_empty_list("assumptions", self.assumptions)
        _require_non_empty_string("time_horizon", self.time_horizon)
        if not isinstance(self.resource_profile, dict) or not self.resource_profile:
            raise ValueError("resource_profile must be a non-empty mapping")
        if not isinstance(self.role_focus, list):
            raise ValueError("role_focus must be a list")
        for role_id in self.role_focus:
            _require_non_empty_string("role_focus item", role_id)
        if not isinstance(self.environment_focus, list):
            raise ValueError("environment_focus must be a list")
        for factor_id in self.environment_focus:
            _require_non_empty_string("environment_focus item", factor_id)
        if self.source_candidate_ref is not None:
            _require_non_empty_string("source_candidate_ref", self.source_candidate_ref)
        seen_ids: set[str] = set()
        for assumption in self.assumptions:
            assumption.validate()
            if assumption.assumption_id in seen_ids:
                raise ValueError(f"duplicate assumption_id in scenario {self.scenario_id}")
            seen_ids.add(assumption.assumption_id)

@dataclass(slots=True)
class Criterion:
    criterion_id: str
    label: str
    description: str
    weight: float
    direction: str

    def validate(self) -> None:
        _require_non_empty_string("criterion_id", self.criterion_id)
        _require_non_empty_string("label", self.label)
        _require_non_empty_string("description", self.description)
        if not 0.0 < self.weight <= 1.0:
            raise ValueError("criterion weight must be between 0.0 and 1.0")
        if self.direction not in ALLOWED_DIRECTIONS:
            raise ValueError(f"direction must be one of {sorted(ALLOWED_DIRECTIONS)}")

@dataclass(slots=True)
class ScoreScale:
    min: float
    max: float

    def validate(self) -> None:
        if self.min >= self.max:
            raise ValueError("score scale minimum must be less than maximum")

@dataclass(slots=True)
class ScoringFramework:
    framework_id: str
    criteria: list[Criterion]
    aggregation_method: str
    confidence_method: str
    score_scale: ScoreScale

    def validate(self) -> None:
        _require_non_empty_string("framework_id", self.framework_id)
        _require_non_empty_list("criteria", self.criteria)
        _require_non_empty_string("aggregation_method", self.aggregation_method)
        _require_non_empty_string("confidence_method", self.confidence_method)
        self.score_scale.validate()

        seen_ids: set[str] = set()
        total_weight = 0.0
        for criterion in self.criteria:
            criterion.validate()
            if criterion.criterion_id in seen_ids:
                raise ValueError("criterion_id values must be unique")
            seen_ids.add(criterion.criterion_id)
            total_weight += criterion.weight
        if not math.isclose(total_weight, 1.0, rel_tol=0.0, abs_tol=1e-9):
            raise ValueError("criterion weights must sum to 1.0")

@dataclass(slots=True)
class RunMetadata:
    created_at: str
    purpose: str
    notes: list[str] = field(default_factory=list)
    random_seed: str | None = None
    lineage: LineageRecord | None = None

    def validate(self) -> None:
        _validate_iso_timestamp("created_at", self.created_at)
        _require_non_empty_string("purpose", self.purpose)
        if not isinstance(self.notes, list):
            raise ValueError("notes must be a list")
        if self.random_seed is not None and not isinstance(self.random_seed, str):
            raise ValueError("random_seed must be a string or null")
        if self.lineage is not None:
            self.lineage.validate()

@dataclass(slots=True)
class SimulationPacket:
    schema_version: str
    simulation_id: str
    decision_question: str
    goal: GoalPacket
    kernel_snapshot: KernelSnapshotPacket
    scenarios: list[ScenarioPacket]
    scoring_framework: ScoringFramework
    shared_assumptions: list[Assumption]
    requested_by: str
    run_metadata: RunMetadata
    lineage: LineageRecord

    def validate(self) -> None:
        _require_non_empty_string("schema_version", self.schema_version)
        _require_non_empty_string("simulation_id", self.simulation_id)
        _require_non_empty_string("decision_question", self.decision_question)
        self.goal.validate()
        self.kernel_snapshot.validate()
        self.scoring_framework.validate()
        _require_non_empty_string("requested_by", self.requested_by)
        self.run_metadata.validate()
        self.lineage.validate()

        if not 2 <= len(self.scenarios) <= 5:
            raise ValueError("v0 requires between 2 and 5 scenarios")
        scenario_ids: set[str] = set()
        time_horizons: set[str] = set()
        for scenario in self.scenarios:
            scenario.validate()
            if scenario.scenario_id in scenario_ids:
                raise ValueError("scenario_id values must be unique")
            scenario_ids.add(scenario.scenario_id)
            time_horizons.add(scenario.time_horizon)
        if len(time_horizons) != 1:
            raise ValueError("all scenarios must use the same time_horizon basis")
        only_horizon = next(iter(time_horizons))
        if only_horizon != self.goal.time_horizon:
            raise ValueError("scenario time_horizon must match goal time_horizon in v0")

        shared_ids: set[str] = set()
        for assumption in self.shared_assumptions:
            assumption.validate()
            if assumption.assumption_id in shared_ids:
                raise ValueError("shared assumption_id values must be unique")
            shared_ids.add(assumption.assumption_id)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

def confidence_average(assumptions: list[Assumption]) -> float:
    if not assumptions:
        return 0.0
    return sum(assumption.confidence for assumption in assumptions) / len(assumptions)

def clamp_to_scale(value: float, scale: ScoreScale) -> float:
    return _clamp(value, scale.min, scale.max)

