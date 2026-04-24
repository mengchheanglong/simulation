"""Result and shadow-execution contracts for the Simulation Layer."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from typing import Any

from .common import *  # noqa: F401,F403
from .packets import *  # noqa: F401,F403

@dataclass(slots=True)
class CriterionScore:
    criterion_id: str
    criterion_label: str
    value: float
    weighted_value: float
    rationale: str

    def validate(self, scale: ScoreScale) -> None:
        _require_non_empty_string("criterion_id", self.criterion_id)
        _require_non_empty_string("criterion_label", self.criterion_label)
        _require_non_empty_string("rationale", self.rationale)
        if not scale.min <= self.value <= scale.max:
            raise ValueError("criterion score value is outside the framework scale")
        if self.weighted_value < 0.0:
            raise ValueError("weighted_value must be non-negative")

@dataclass(slots=True)
class RiskMap:
    breaks_first: list[str]
    uncertainties: list[str]
    operator_attention_dependencies: list[str]
    lock_in_risks: list[str]
    reversibility_risks: list[str]

    def validate(self) -> None:
        for field_name, value in (
            ("breaks_first", self.breaks_first),
            ("uncertainties", self.uncertainties),
            ("operator_attention_dependencies", self.operator_attention_dependencies),
            ("lock_in_risks", self.lock_in_risks),
            ("reversibility_risks", self.reversibility_risks),
        ):
            if not isinstance(value, list):
                raise ValueError(f"{field_name} must be a list")

@dataclass(slots=True)
class RoleInteractionAssessment:
    primary_roles: list[str]
    constrained_roles: list[str]
    coordination_cost: float
    throughput_pressure: float
    review_bottleneck: str
    interaction_notes: list[str]

    def validate(self) -> None:
        if not isinstance(self.primary_roles, list):
            raise ValueError("primary_roles must be a list")
        if not isinstance(self.constrained_roles, list):
            raise ValueError("constrained_roles must be a list")
        for role_id in self.primary_roles:
            _require_non_empty_string("primary_roles item", role_id)
        for role_id in self.constrained_roles:
            _require_non_empty_string("constrained_roles item", role_id)
        if not 0.0 <= self.coordination_cost <= 10.0:
            raise ValueError("coordination_cost must be between 0.0 and 10.0")
        if not 0.0 <= self.throughput_pressure <= 10.0:
            raise ValueError("throughput_pressure must be between 0.0 and 10.0")
        _require_non_empty_string("review_bottleneck", self.review_bottleneck)
        if not isinstance(self.interaction_notes, list) or not self.interaction_notes:
            raise ValueError("interaction_notes must be a non-empty list")

@dataclass(slots=True)
class EnvironmentAssessment:
    primary_factors: list[str]
    external_pressure_score: float
    delay_risk_score: float
    market_signal_clarity: float
    uncertainty_penalty: float
    assessment_notes: list[str]

    def validate(self) -> None:
        if not isinstance(self.primary_factors, list):
            raise ValueError("primary_factors must be a list")
        for factor_id in self.primary_factors:
            _require_non_empty_string("primary_factors item", factor_id)
        for field_name, value in (
            ("external_pressure_score", self.external_pressure_score),
            ("delay_risk_score", self.delay_risk_score),
            ("market_signal_clarity", self.market_signal_clarity),
            ("uncertainty_penalty", self.uncertainty_penalty),
        ):
            if not 0.0 <= value <= 10.0:
                raise ValueError(f"{field_name} must be between 0.0 and 10.0")
        if not isinstance(self.assessment_notes, list) or not self.assessment_notes:
            raise ValueError("assessment_notes must be a non-empty list")

@dataclass(slots=True)
class ActorResponseProjection:
    actor_id: str
    actor_label: str
    response_kind: str
    effect_direction: str
    response_timing: str
    response_intensity: float
    rationale: str

    def validate(self) -> None:
        _require_non_empty_string("actor_id", self.actor_id)
        _require_non_empty_string("actor_label", self.actor_label)
        if self.response_kind not in ALLOWED_ACTOR_RESPONSE_KINDS:
            raise ValueError(f"response_kind must be one of {sorted(ALLOWED_ACTOR_RESPONSE_KINDS)}")
        if self.effect_direction not in {"pressure", "support", "constraint", "neutral"}:
            raise ValueError("effect_direction must be one of ['constraint', 'neutral', 'pressure', 'support']")
        if self.response_timing not in ALLOWED_ACTOR_RESPONSE_TIMINGS:
            raise ValueError(f"response_timing must be one of {sorted(ALLOWED_ACTOR_RESPONSE_TIMINGS)}")
        if not 0.0 <= self.response_intensity <= 10.0:
            raise ValueError("response_intensity must be between 0.0 and 10.0")
        _require_non_empty_string("rationale", self.rationale)

@dataclass(slots=True)
class ActorInteractionEvent:
    source_actor_id: str
    target_actor_id: str
    interaction_kind: str
    effect_direction: str
    intensity: float
    rationale: str

    def validate(self) -> None:
        _require_non_empty_string("source_actor_id", self.source_actor_id)
        _require_non_empty_string("target_actor_id", self.target_actor_id)
        if self.interaction_kind not in ALLOWED_ACTOR_INTERACTION_KINDS:
            raise ValueError(
                f"interaction_kind must be one of {sorted(ALLOWED_ACTOR_INTERACTION_KINDS)}"
            )
        if self.effect_direction not in {"pressure", "support", "constraint", "neutral"}:
            raise ValueError("effect_direction must be one of ['constraint', 'neutral', 'pressure', 'support']")
        if not 0.0 <= self.intensity <= 10.0:
            raise ValueError("intensity must be between 0.0 and 10.0")
        _require_non_empty_string("rationale", self.rationale)

@dataclass(slots=True)
class ActorRelationshipEdgeSummary:
    source_actor_id: str
    target_actor_id: str
    relationship_kind: str
    effect_direction: str
    strength: float
    source_kind: str
    rationale: str

    def validate(self) -> None:
        _require_non_empty_string("source_actor_id", self.source_actor_id)
        _require_non_empty_string("target_actor_id", self.target_actor_id)
        if self.source_actor_id == self.target_actor_id:
            raise ValueError("relationship edges must connect two distinct actors")
        if self.relationship_kind not in ALLOWED_ACTOR_RELATIONSHIP_KINDS:
            raise ValueError(
                f"relationship_kind must be one of {sorted(ALLOWED_ACTOR_RELATIONSHIP_KINDS)}"
            )
        if self.effect_direction not in ALLOWED_ACTOR_RELATIONSHIP_EFFECTS:
            raise ValueError(
                f"effect_direction must be one of {sorted(ALLOWED_ACTOR_RELATIONSHIP_EFFECTS)}"
            )
        if not 0.0 <= self.strength <= 10.0:
            raise ValueError("relationship edge strength must be between 0.0 and 10.0")
        if self.source_kind not in {"copied_state", "inferred"}:
            raise ValueError("source_kind must be 'copied_state' or 'inferred'")
        _require_non_empty_string("rationale", self.rationale)

@dataclass(slots=True)
class ActorRelationshipGraphAssessment:
    connected_actor_ids: list[str]
    relationship_edges: list[ActorRelationshipEdgeSummary]
    support_edge_count: int
    pressure_edge_count: int
    highest_centrality_actor_ids: list[str]
    graph_notes: list[str]

    def validate(self) -> None:
        if not isinstance(self.connected_actor_ids, list):
            raise ValueError("connected_actor_ids must be a list")
        for actor_id in self.connected_actor_ids:
            _require_non_empty_string("connected_actor_ids item", actor_id)
        if not isinstance(self.relationship_edges, list):
            raise ValueError("relationship_edges must be a list")
        seen_pairs: set[tuple[str, str]] = set()
        for edge in self.relationship_edges:
            edge.validate()
            edge_key = tuple(sorted((edge.source_actor_id, edge.target_actor_id)))
            if edge_key in seen_pairs:
                raise ValueError("relationship_edges must be unique per actor pair")
            seen_pairs.add(edge_key)
        if self.support_edge_count < 0 or self.pressure_edge_count < 0:
            raise ValueError("relationship edge counts must be non-negative")
        if not isinstance(self.highest_centrality_actor_ids, list):
            raise ValueError("highest_centrality_actor_ids must be a list")
        for actor_id in self.highest_centrality_actor_ids:
            _require_non_empty_string("highest_centrality_actor_ids item", actor_id)
        if not isinstance(self.graph_notes, list) or not self.graph_notes:
            raise ValueError("graph_notes must be a non-empty list")

@dataclass(slots=True)
class ActorSocietyCycle:
    cycle_id: str
    cycle_index: int
    active_actor_ids: list[str]
    interaction_events: list[ActorInteractionEvent]
    competition_shift: float
    adoption_shift: float
    support_shift: float
    volatility: float
    notes: list[str]

    def validate(self) -> None:
        _require_non_empty_string("cycle_id", self.cycle_id)
        if self.cycle_index < 1:
            raise ValueError("cycle_index must be >= 1")
        if not isinstance(self.active_actor_ids, list) or not self.active_actor_ids:
            raise ValueError("active_actor_ids must be a non-empty list")
        for actor_id in self.active_actor_ids:
            _require_non_empty_string("active_actor_ids item", actor_id)
        if not isinstance(self.interaction_events, list):
            raise ValueError("interaction_events must be a list")
        for event in self.interaction_events:
            event.validate()
        for field_name, value in (
            ("competition_shift", self.competition_shift),
            ("adoption_shift", self.adoption_shift),
            ("support_shift", self.support_shift),
            ("volatility", self.volatility),
        ):
            if not 0.0 <= value <= 10.0:
                raise ValueError(f"{field_name} must be between 0.0 and 10.0")
        if not isinstance(self.notes, list) or not self.notes:
            raise ValueError("notes must be a non-empty list")

@dataclass(slots=True)
class ExternalActorAssessment:
    primary_actors: list[str]
    competition_pressure: float
    adoption_friction: float
    ecosystem_support: float
    ecosystem_volatility: float
    actor_responses: list[ActorResponseProjection]
    relationship_graph: ActorRelationshipGraphAssessment
    interaction_cycles: list[ActorSocietyCycle]
    assessment_notes: list[str]

    def validate(self) -> None:
        if not isinstance(self.primary_actors, list):
            raise ValueError("primary_actors must be a list")
        for actor_id in self.primary_actors:
            _require_non_empty_string("primary_actors item", actor_id)
        for field_name, value in (
            ("competition_pressure", self.competition_pressure),
            ("adoption_friction", self.adoption_friction),
            ("ecosystem_support", self.ecosystem_support),
            ("ecosystem_volatility", self.ecosystem_volatility),
        ):
            if not 0.0 <= value <= 10.0:
                raise ValueError(f"{field_name} must be between 0.0 and 10.0")
        if not isinstance(self.actor_responses, list):
            raise ValueError("actor_responses must be a list")
        for response in self.actor_responses:
            response.validate()
        self.relationship_graph.validate()
        if not isinstance(self.interaction_cycles, list):
            raise ValueError("interaction_cycles must be a list")
        for cycle in self.interaction_cycles:
            cycle.validate()
        if not isinstance(self.assessment_notes, list) or not self.assessment_notes:
            raise ValueError("assessment_notes must be a non-empty list")

@dataclass(slots=True)
class UncertaintyRange:
    low: float
    expected: float
    high: float
    unit: str
    label: str
    notes: list[str]

    def validate(self) -> None:
        if self.low > self.expected or self.expected > self.high:
            raise ValueError("uncertainty range must satisfy low <= expected <= high")
        _require_non_empty_string("unit", self.unit)
        _require_non_empty_string("label", self.label)
        if not isinstance(self.notes, list) or not self.notes:
            raise ValueError("uncertainty range notes must be a non-empty list")

@dataclass(slots=True)
class ScenarioProgressStep:
    step_id: str
    label: str
    phase_index: int
    timing_range: UncertaintyRange
    gating_factor: str
    uncertainty_note: str

    def validate(self) -> None:
        _require_non_empty_string("step_id", self.step_id)
        _require_non_empty_string("label", self.label)
        if self.phase_index < 1:
            raise ValueError("phase_index must be >= 1")
        self.timing_range.validate()
        _require_non_empty_string("gating_factor", self.gating_factor)
        _require_non_empty_string("uncertainty_note", self.uncertainty_note)

@dataclass(slots=True)
class ConditionalBranchOutcome:
    branch_kind: str
    trigger: str
    projected_progress: float
    projected_learning: float
    projected_risk: float
    projected_decision_debt: float
    projected_confidence: float
    recommended_adjustment: str

    def validate(self) -> None:
        if self.branch_kind not in ALLOWED_SHADOW_BRANCH_KINDS:
            raise ValueError(f"branch_kind must be one of {sorted(ALLOWED_SHADOW_BRANCH_KINDS)}")
        _require_non_empty_string("trigger", self.trigger)
        _require_non_empty_string("recommended_adjustment", self.recommended_adjustment)
        for field_name, value in (
            ("projected_progress", self.projected_progress),
            ("projected_learning", self.projected_learning),
            ("projected_risk", self.projected_risk),
            ("projected_decision_debt", self.projected_decision_debt),
        ):
            if not 0.0 <= value <= 10.0:
                raise ValueError(f"{field_name} must be between 0.0 and 10.0")
        if not 0.0 <= self.projected_confidence <= 1.0:
            raise ValueError("projected_confidence must be between 0.0 and 1.0")

@dataclass(slots=True)
class BranchConditionedModifier:
    progress_delta: float
    learning_delta: float
    risk_delta: float
    decision_debt_delta: float
    confidence_delta: float
    rationale: str

    def validate(self) -> None:
        for field_name, value in (
            ("progress_delta", self.progress_delta),
            ("learning_delta", self.learning_delta),
            ("risk_delta", self.risk_delta),
            ("decision_debt_delta", self.decision_debt_delta),
        ):
            if not -1.0 <= value <= 1.0:
                raise ValueError(f"{field_name} must be between -1.0 and 1.0")
        if not -0.2 <= self.confidence_delta <= 0.2:
            raise ValueError("confidence_delta must be between -0.2 and 0.2")
        _require_non_empty_string("rationale", self.rationale)

@dataclass(slots=True)
class BranchSelectedPhaseAdjustment:
    source_step_id: str
    selected_branch_kind: str
    adaptation_status: str
    next_step_modifier: BranchConditionedModifier
    selection_rationale: str

    def validate(self) -> None:
        _require_non_empty_string("source_step_id", self.source_step_id)
        if self.selected_branch_kind not in ALLOWED_SHADOW_BRANCH_KINDS:
            raise ValueError(f"selected_branch_kind must be one of {sorted(ALLOWED_SHADOW_BRANCH_KINDS)}")
        if self.adaptation_status not in ALLOWED_PHASE_ADAPTATION_STATUSES:
            raise ValueError(
                f"adaptation_status must be one of {sorted(ALLOWED_PHASE_ADAPTATION_STATUSES)}"
            )
        self.next_step_modifier.validate()
        _require_non_empty_string("selection_rationale", self.selection_rationale)

@dataclass(slots=True)
class ShadowExecutionStep:
    step_id: str
    label: str
    phase_index: int
    step_type: str
    cumulative_progress: float
    cumulative_learning: float
    cumulative_risk: float
    cumulative_decision_debt: float
    confidence_after_step: float
    signal_reached: bool
    phase_adaptation_status: str
    branch_selected_adjustment: BranchSelectedPhaseAdjustment | None
    branch_outcomes: list[ConditionalBranchOutcome]
    notes: list[str]

    def validate(self) -> None:
        _require_non_empty_string("step_id", self.step_id)
        _require_non_empty_string("label", self.label)
        _require_non_empty_string("step_type", self.step_type)
        if self.phase_index < 1:
            raise ValueError("phase_index must be >= 1")
        for field_name, value in (
            ("cumulative_progress", self.cumulative_progress),
            ("cumulative_learning", self.cumulative_learning),
            ("cumulative_risk", self.cumulative_risk),
            ("cumulative_decision_debt", self.cumulative_decision_debt),
        ):
            if not 0.0 <= value <= 10.0:
                raise ValueError(f"{field_name} must be between 0.0 and 10.0")
        if not 0.0 <= self.confidence_after_step <= 1.0:
            raise ValueError("confidence_after_step must be between 0.0 and 1.0")
        if not isinstance(self.signal_reached, bool):
            raise ValueError("signal_reached must be boolean")
        if self.phase_adaptation_status not in ALLOWED_PHASE_ADAPTATION_STATUSES:
            raise ValueError(
                f"phase_adaptation_status must be one of {sorted(ALLOWED_PHASE_ADAPTATION_STATUSES)}"
            )
        if self.branch_selected_adjustment is not None:
            self.branch_selected_adjustment.validate()
        if not isinstance(self.branch_outcomes, list) or not self.branch_outcomes:
            raise ValueError("branch_outcomes must be a non-empty list")
        for branch in self.branch_outcomes:
            branch.validate()
        if not isinstance(self.notes, list) or not self.notes:
            raise ValueError("notes must be a non-empty list")

@dataclass(slots=True)
class ScenarioResult:
    scenario_id: str
    assumptions: list[Assumption]
    scores: list[CriterionScore]
    weighted_score: float
    scenario_confidence: float
    upside: list[str]
    downside: list[str]
    bottlenecks: list[str]
    fragile_points: list[str]
    hidden_dependencies: list[str]
    second_order_effects: list[str]
    risk_map: RiskMap
    role_interaction: RoleInteractionAssessment
    environment_assessment: EnvironmentAssessment
    weighted_score_range: UncertaintyRange
    projected_signal_window: UncertaintyRange
    progression_steps: list[ScenarioProgressStep]
    shadow_execution_trace: list[ShadowExecutionStep]
    external_actor_assessment: ExternalActorAssessment | None = None

    def validate(self, framework: ScoringFramework) -> None:
        _require_non_empty_string("scenario_id", self.scenario_id)
        _require_non_empty_list("assumptions", self.assumptions)
        _require_non_empty_list("scores", self.scores)
        for assumption in self.assumptions:
            assumption.validate()
        if self.weighted_score < 0.0:
            raise ValueError("weighted_score must be non-negative")
        if not 0.0 <= self.scenario_confidence <= 1.0:
            raise ValueError("scenario_confidence must be between 0.0 and 1.0")
        if not isinstance(self.upside, list) or not self.upside:
            raise ValueError("upside must be a non-empty list")
        if not isinstance(self.downside, list) or not self.downside:
            raise ValueError("downside must be a non-empty list")
        if not isinstance(self.bottlenecks, list) or not self.bottlenecks:
            raise ValueError("bottlenecks must be a non-empty list")
        if not isinstance(self.fragile_points, list) or not self.fragile_points:
            raise ValueError("fragile_points must be a non-empty list")
        if not isinstance(self.hidden_dependencies, list) or not self.hidden_dependencies:
            raise ValueError("hidden_dependencies must be a non-empty list")
        if not isinstance(self.second_order_effects, list) or not self.second_order_effects:
            raise ValueError("second_order_effects must be a non-empty list")
        self.risk_map.validate()
        self.role_interaction.validate()
        self.environment_assessment.validate()
        if self.external_actor_assessment is not None:
            self.external_actor_assessment.validate()
        self.weighted_score_range.validate()
        self.projected_signal_window.validate()
        if not isinstance(self.progression_steps, list) or not self.progression_steps:
            raise ValueError("progression_steps must be a non-empty list")
        for step in self.progression_steps:
            step.validate()
        if not isinstance(self.shadow_execution_trace, list) or not self.shadow_execution_trace:
            raise ValueError("shadow_execution_trace must be a non-empty list")
        for step in self.shadow_execution_trace:
            step.validate()

        framework_ids = {criterion.criterion_id for criterion in framework.criteria}
        score_ids = set()
        for score in self.scores:
            score.validate(framework.score_scale)
            score_ids.add(score.criterion_id)
        if score_ids != framework_ids:
            raise ValueError("every scenario must receive one score for each framework criterion")

@dataclass(slots=True)
class ComparisonSummary:
    ranking: list[str]
    favored_scenario_id: str
    main_reason: str
    confidence_notes: list[str]
    missing_information: list[str]

    def validate(self) -> None:
        _require_non_empty_list("ranking", self.ranking)
        _require_non_empty_string("favored_scenario_id", self.favored_scenario_id)
        _require_non_empty_string("main_reason", self.main_reason)
        if not isinstance(self.confidence_notes, list):
            raise ValueError("confidence_notes must be a list")
        if not isinstance(self.missing_information, list):
            raise ValueError("missing_information must be a list")
        if self.ranking[0] != self.favored_scenario_id:
            raise ValueError("favored_scenario_id must match the first ranking entry")

@dataclass(slots=True)
class ValidationStep:
    name: str
    description: str
    why_this_next: str
    success_signal: str
    failure_signal: str

    def validate(self) -> None:
        _require_non_empty_string("name", self.name)
        _require_non_empty_string("description", self.description)
        _require_non_empty_string("why_this_next", self.why_this_next)
        _require_non_empty_string("success_signal", self.success_signal)
        _require_non_empty_string("failure_signal", self.failure_signal)

@dataclass(slots=True)
class ConfidenceBand:
    low: float
    high: float
    overall_confidence: float
    label: str
    notes: list[str]

    def validate(self) -> None:
        if not 0.0 <= self.low <= 1.0:
            raise ValueError("confidence low must be between 0.0 and 1.0")
        if not 0.0 <= self.high <= 1.0:
            raise ValueError("confidence high must be between 0.0 and 1.0")
        if self.low > self.high:
            raise ValueError("confidence low must be <= high")
        if not self.low <= self.overall_confidence <= self.high:
            raise ValueError("overall_confidence must be within the confidence band")
        _require_non_empty_string("label", self.label)
        if not isinstance(self.notes, list):
            raise ValueError("confidence band notes must be a list")

@dataclass(slots=True)
class SimulationResultPacket:
    schema_version: str
    simulator_version: str
    simulation_id: str
    evaluated_at: str
    scenario_results: list[ScenarioResult]
    comparison: ComparisonSummary
    recommended_validation_step: ValidationStep
    confidence_band: ConfidenceBand
    reasoning_basis: list[str]
    run_metadata: RunMetadata
    source_packet_lineage_id: str
    lineage: LineageRecord

    def validate_against_packet(self, packet: SimulationPacket) -> None:
        packet.validate()
        _require_non_empty_string("schema_version", self.schema_version)
        _require_non_empty_string("simulator_version", self.simulator_version)
        if self.simulation_id != packet.simulation_id:
            raise ValueError("result simulation_id must match the input packet")
        _validate_iso_timestamp("evaluated_at", self.evaluated_at)
        _require_non_empty_list("scenario_results", self.scenario_results)
        self.comparison.validate()
        self.recommended_validation_step.validate()
        self.confidence_band.validate()
        _require_non_empty_list("reasoning_basis", self.reasoning_basis)
        self.run_metadata.validate()
        _require_non_empty_string("source_packet_lineage_id", self.source_packet_lineage_id)
        self.lineage.validate()
        if self.source_packet_lineage_id != packet.lineage.lineage_id:
            raise ValueError("source_packet_lineage_id must match the input packet lineage")
        if self.lineage.parent_lineage_id not in {None, self.source_packet_lineage_id}:
            raise ValueError("result lineage parent must be empty or match the source packet lineage")

        packet_ids = {scenario.scenario_id for scenario in packet.scenarios}
        result_ids = {result.scenario_id for result in self.scenario_results}
        if packet_ids != result_ids:
            raise ValueError("result scenarios must match input scenarios exactly")
        if set(self.comparison.ranking) != packet_ids:
            raise ValueError("comparison ranking must include each scenario exactly once")

        for result in self.scenario_results:
            result.validate(packet.scoring_framework)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

