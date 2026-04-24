"""JSON serialization helpers for Simulation Layer v0 contracts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..contracts import (
    Assumption,
    ActorInteractionEvent,
    ActorRelationshipEdgeSummary,
    ActorRelationshipGraphAssessment,
    ActorResponseProjection,
    ActorSocietyCycle,
    BranchConditionedModifier,
    BranchSelectedPhaseAdjustment,
    CalibrationRecord,
    ComparisonSummary,
    ConditionalBranchOutcome,
    ConfidenceBand,
    Criterion,
    CriterionScore,
    EnvironmentAssessment,
    EnvironmentFactor,
    ExternalActorRelationshipEdge,
    ExternalActorAssessment,
    ExternalActorProjection,
    GoalPacket,
    KernelSnapshotPacket,
    LineageRecord,
    ObservedActorResponseSignal,
    ObservedOutcome,
    RiskMap,
    RoleInteractionAssessment,
    RoleProjection,
    RunMetadata,
    ScenarioPacket,
    ScenarioProgressStep,
    ScenarioResult,
    ShadowExecutionStep,
    ScoreScale,
    ScoringFramework,
    SimulationPacket,
    SimulationResultPacket,
    UncertaintyRange,
    ValidationStep,
)


def _read_json(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Top-level JSON document must be an object")
    return data


def write_json(path: str | Path, payload: Any, *, indent: int = 2) -> None:
    Path(path).write_text(json.dumps(payload, indent=indent, ensure_ascii=False), encoding="utf-8")


def lineage_record_from_dict(data: dict[str, Any]) -> LineageRecord:
    record = LineageRecord(
        lineage_id=data["lineage_id"],
        parent_lineage_id=data.get("parent_lineage_id"),
        source_kind=data.get("source_kind"),
        source_ref=data.get("source_ref"),
    )
    record.validate()
    return record


def assumption_from_dict(data: dict[str, Any]) -> Assumption:
    return Assumption(
        assumption_id=data["assumption_id"],
        statement=data["statement"],
        type=data["type"],
        confidence=data["confidence"],
        sensitivity=data["sensitivity"],
        source_ref=data.get("source_ref"),
        source_type=data.get("source_type"),
    )


def role_projection_from_dict(data: dict[str, Any]) -> RoleProjection:
    role = RoleProjection(
        role_id=data["role_id"],
        role_label=data["role_label"],
        responsibility=data["responsibility"],
        current_load=data["current_load"],
        capacity=data["capacity"],
        coordination_mode=data["coordination_mode"],
        review_authority=data["review_authority"],
        confidence=data["confidence"],
    )
    role.validate()
    return role


def environment_factor_from_dict(data: dict[str, Any]) -> EnvironmentFactor:
    factor = EnvironmentFactor(
        factor_id=data["factor_id"],
        label=data["label"],
        category=data["category"],
        state=data["state"],
        impact_level=data["impact_level"],
        confidence=data["confidence"],
        notes=list(data.get("notes", [])),
    )
    factor.validate()
    return factor


def external_actor_projection_from_dict(data: dict[str, Any]) -> ExternalActorProjection:
    actor = ExternalActorProjection(
        actor_id=data["actor_id"],
        actor_label=data["actor_label"],
        actor_type=data["actor_type"],
        stance=data["stance"],
        influence_level=data["influence_level"],
        responsiveness=data["responsiveness"],
        notes=list(data.get("notes", [])),
    )
    actor.validate()
    return actor


def external_actor_relationship_edge_from_dict(data: dict[str, Any]) -> ExternalActorRelationshipEdge:
    edge = ExternalActorRelationshipEdge(
        source_actor_id=data["source_actor_id"],
        target_actor_id=data["target_actor_id"],
        relationship_kind=data["relationship_kind"],
        strength=data["strength"],
        notes=list(data.get("notes", [])),
    )
    edge.validate()
    return edge


def goal_packet_from_dict(data: dict[str, Any]) -> GoalPacket:
    return GoalPacket(
        goal_id=data["goal_id"],
        goal_statement=data["goal_statement"],
        why_now=data["why_now"],
        constraints=list(data["constraints"]),
        success_criteria=list(data["success_criteria"]),
        time_horizon=data["time_horizon"],
        adoption_target=data.get("adoption_target"),
        goal_owner=data.get("goal_owner"),
        source_ref=data.get("source_ref"),
    )


def kernel_snapshot_from_dict(data: dict[str, Any]) -> KernelSnapshotPacket:
    return KernelSnapshotPacket(
        snapshot_id=data["snapshot_id"],
        captured_at=data["captured_at"],
        copied_state_source=data["copied_state_source"],
        system_status_summary=data["system_status_summary"],
        org_state=dict(data["org_state"]),
        active_capabilities=list(data["active_capabilities"]),
        current_bottlenecks=list(data["current_bottlenecks"]),
        review_pressure=data["review_pressure"],
        candidate_plan_refs=list(data["candidate_plan_refs"]),
        role_projections=[role_projection_from_dict(item) for item in data.get("role_projections", [])],
        environment_factors=[environment_factor_from_dict(item) for item in data.get("environment_factors", [])],
        external_actor_projections=[
            external_actor_projection_from_dict(item) for item in data.get("external_actor_projections", [])
        ],
        external_actor_relationships=[
            external_actor_relationship_edge_from_dict(item)
            for item in data.get("external_actor_relationships", [])
        ],
        source_ref=data.get("source_ref"),
    )


def scenario_packet_from_dict(data: dict[str, Any]) -> ScenarioPacket:
    return ScenarioPacket(
        scenario_id=data["scenario_id"],
        name=data["name"],
        hypothesis=data["hypothesis"],
        plan_outline=list(data["plan_outline"]),
        assumptions=[assumption_from_dict(item) for item in data["assumptions"]],
        time_horizon=data["time_horizon"],
        resource_profile=dict(data["resource_profile"]),
        role_focus=list(data.get("role_focus", [])),
        environment_focus=list(data.get("environment_focus", [])),
        source_candidate_ref=data.get("source_candidate_ref"),
    )


def criterion_from_dict(data: dict[str, Any]) -> Criterion:
    return Criterion(
        criterion_id=data["criterion_id"],
        label=data["label"],
        description=data["description"],
        weight=data["weight"],
        direction=data["direction"],
    )


def scoring_framework_from_dict(data: dict[str, Any]) -> ScoringFramework:
    score_scale = data["score_scale"]
    return ScoringFramework(
        framework_id=data["framework_id"],
        criteria=[criterion_from_dict(item) for item in data["criteria"]],
        aggregation_method=data["aggregation_method"],
        confidence_method=data["confidence_method"],
        score_scale=ScoreScale(min=score_scale["min"], max=score_scale["max"]),
    )


def run_metadata_from_dict(data: dict[str, Any]) -> RunMetadata:
    return RunMetadata(
        created_at=data["created_at"],
        purpose=data["purpose"],
        notes=list(data.get("notes", [])),
        random_seed=data.get("random_seed"),
        lineage=lineage_record_from_dict(data["lineage"]) if data.get("lineage") else None,
    )


def simulation_packet_from_dict(data: dict[str, Any]) -> SimulationPacket:
    packet = SimulationPacket(
        schema_version=data["schema_version"],
        simulation_id=data["simulation_id"],
        decision_question=data["decision_question"],
        goal=goal_packet_from_dict(data["goal"]),
        kernel_snapshot=kernel_snapshot_from_dict(data["kernel_snapshot"]),
        scenarios=[scenario_packet_from_dict(item) for item in data["scenarios"]],
        scoring_framework=scoring_framework_from_dict(data["scoring_framework"]),
        shared_assumptions=[assumption_from_dict(item) for item in data.get("shared_assumptions", [])],
        requested_by=data["requested_by"],
        run_metadata=run_metadata_from_dict(data["run_metadata"]),
        lineage=lineage_record_from_dict(data["lineage"]),
    )
    packet.validate()
    return packet


def load_simulation_packet(path: str | Path) -> SimulationPacket:
    return simulation_packet_from_dict(_read_json(path))


def criterion_score_from_dict(data: dict[str, Any]) -> CriterionScore:
    return CriterionScore(
        criterion_id=data["criterion_id"],
        criterion_label=data["criterion_label"],
        value=data["value"],
        weighted_value=data["weighted_value"],
        rationale=data["rationale"],
    )


def risk_map_from_dict(data: dict[str, Any]) -> RiskMap:
    return RiskMap(
        breaks_first=list(data["breaks_first"]),
        uncertainties=list(data["uncertainties"]),
        operator_attention_dependencies=list(data["operator_attention_dependencies"]),
        lock_in_risks=list(data["lock_in_risks"]),
        reversibility_risks=list(data["reversibility_risks"]),
    )


def role_interaction_assessment_from_dict(data: dict[str, Any]) -> RoleInteractionAssessment:
    assessment = RoleInteractionAssessment(
        primary_roles=list(data["primary_roles"]),
        constrained_roles=list(data["constrained_roles"]),
        coordination_cost=data["coordination_cost"],
        throughput_pressure=data["throughput_pressure"],
        review_bottleneck=data["review_bottleneck"],
        interaction_notes=list(data["interaction_notes"]),
    )
    assessment.validate()
    return assessment


def environment_assessment_from_dict(data: dict[str, Any]) -> EnvironmentAssessment:
    assessment = EnvironmentAssessment(
        primary_factors=list(data["primary_factors"]),
        external_pressure_score=data["external_pressure_score"],
        delay_risk_score=data["delay_risk_score"],
        market_signal_clarity=data["market_signal_clarity"],
        uncertainty_penalty=data["uncertainty_penalty"],
        assessment_notes=list(data["assessment_notes"]),
    )
    assessment.validate()
    return assessment


def external_actor_assessment_from_dict(data: dict[str, Any]) -> ExternalActorAssessment:
    assessment = ExternalActorAssessment(
        primary_actors=list(data["primary_actors"]),
        competition_pressure=data["competition_pressure"],
        adoption_friction=data["adoption_friction"],
        ecosystem_support=data["ecosystem_support"],
        ecosystem_volatility=data.get("ecosystem_volatility", 0.0),
        actor_responses=[actor_response_projection_from_dict(item) for item in data.get("actor_responses", [])],
        relationship_graph=actor_relationship_graph_assessment_from_dict(data["relationship_graph"]),
        interaction_cycles=[actor_society_cycle_from_dict(item) for item in data.get("interaction_cycles", [])],
        assessment_notes=list(data["assessment_notes"]),
    )
    assessment.validate()
    return assessment


def actor_response_projection_from_dict(data: dict[str, Any]) -> ActorResponseProjection:
    projection = ActorResponseProjection(
        actor_id=data["actor_id"],
        actor_label=data["actor_label"],
        response_kind=data["response_kind"],
        effect_direction=data["effect_direction"],
        response_timing=data["response_timing"],
        response_intensity=data["response_intensity"],
        rationale=data["rationale"],
    )
    projection.validate()
    return projection


def actor_interaction_event_from_dict(data: dict[str, Any]) -> ActorInteractionEvent:
    event = ActorInteractionEvent(
        source_actor_id=data["source_actor_id"],
        target_actor_id=data["target_actor_id"],
        interaction_kind=data["interaction_kind"],
        effect_direction=data["effect_direction"],
        intensity=data["intensity"],
        rationale=data["rationale"],
    )
    event.validate()
    return event


def actor_relationship_edge_summary_from_dict(data: dict[str, Any]) -> ActorRelationshipEdgeSummary:
    edge = ActorRelationshipEdgeSummary(
        source_actor_id=data["source_actor_id"],
        target_actor_id=data["target_actor_id"],
        relationship_kind=data["relationship_kind"],
        effect_direction=data["effect_direction"],
        strength=data["strength"],
        source_kind=data["source_kind"],
        rationale=data["rationale"],
    )
    edge.validate()
    return edge


def actor_relationship_graph_assessment_from_dict(data: dict[str, Any]) -> ActorRelationshipGraphAssessment:
    assessment = ActorRelationshipGraphAssessment(
        connected_actor_ids=list(data["connected_actor_ids"]),
        relationship_edges=[
            actor_relationship_edge_summary_from_dict(item) for item in data.get("relationship_edges", [])
        ],
        support_edge_count=data["support_edge_count"],
        pressure_edge_count=data["pressure_edge_count"],
        highest_centrality_actor_ids=list(data["highest_centrality_actor_ids"]),
        graph_notes=list(data["graph_notes"]),
    )
    assessment.validate()
    return assessment


def actor_society_cycle_from_dict(data: dict[str, Any]) -> ActorSocietyCycle:
    cycle = ActorSocietyCycle(
        cycle_id=data["cycle_id"],
        cycle_index=data["cycle_index"],
        active_actor_ids=list(data["active_actor_ids"]),
        interaction_events=[actor_interaction_event_from_dict(item) for item in data["interaction_events"]],
        competition_shift=data["competition_shift"],
        adoption_shift=data["adoption_shift"],
        support_shift=data["support_shift"],
        volatility=data["volatility"],
        notes=list(data["notes"]),
    )
    cycle.validate()
    return cycle


def uncertainty_range_from_dict(data: dict[str, Any]) -> UncertaintyRange:
    uncertainty_range = UncertaintyRange(
        low=data["low"],
        expected=data["expected"],
        high=data["high"],
        unit=data["unit"],
        label=data["label"],
        notes=list(data["notes"]),
    )
    uncertainty_range.validate()
    return uncertainty_range


def scenario_progress_step_from_dict(data: dict[str, Any]) -> ScenarioProgressStep:
    step = ScenarioProgressStep(
        step_id=data["step_id"],
        label=data["label"],
        phase_index=data["phase_index"],
        timing_range=uncertainty_range_from_dict(data["timing_range"]),
        gating_factor=data["gating_factor"],
        uncertainty_note=data["uncertainty_note"],
    )
    step.validate()
    return step


def conditional_branch_outcome_from_dict(data: dict[str, Any]) -> ConditionalBranchOutcome:
    outcome = ConditionalBranchOutcome(
        branch_kind=data["branch_kind"],
        trigger=data["trigger"],
        projected_progress=data["projected_progress"],
        projected_learning=data["projected_learning"],
        projected_risk=data["projected_risk"],
        projected_decision_debt=data["projected_decision_debt"],
        projected_confidence=data["projected_confidence"],
        recommended_adjustment=data["recommended_adjustment"],
    )
    outcome.validate()
    return outcome


def branch_conditioned_modifier_from_dict(data: dict[str, Any]) -> BranchConditionedModifier:
    modifier = BranchConditionedModifier(
        progress_delta=data["progress_delta"],
        learning_delta=data["learning_delta"],
        risk_delta=data["risk_delta"],
        decision_debt_delta=data["decision_debt_delta"],
        confidence_delta=data["confidence_delta"],
        rationale=data["rationale"],
    )
    modifier.validate()
    return modifier


def branch_selected_phase_adjustment_from_dict(data: dict[str, Any]) -> BranchSelectedPhaseAdjustment:
    adjustment = BranchSelectedPhaseAdjustment(
        source_step_id=data["source_step_id"],
        selected_branch_kind=data["selected_branch_kind"],
        adaptation_status=data["adaptation_status"],
        next_step_modifier=branch_conditioned_modifier_from_dict(data["next_step_modifier"]),
        selection_rationale=data["selection_rationale"],
    )
    adjustment.validate()
    return adjustment


def shadow_execution_step_from_dict(data: dict[str, Any]) -> ShadowExecutionStep:
    step = ShadowExecutionStep(
        step_id=data["step_id"],
        label=data["label"],
        phase_index=data["phase_index"],
        step_type=data["step_type"],
        cumulative_progress=data["cumulative_progress"],
        cumulative_learning=data["cumulative_learning"],
        cumulative_risk=data["cumulative_risk"],
        cumulative_decision_debt=data["cumulative_decision_debt"],
        confidence_after_step=data["confidence_after_step"],
        signal_reached=data["signal_reached"],
        phase_adaptation_status=data.get("phase_adaptation_status", "none"),
        branch_selected_adjustment=(
            branch_selected_phase_adjustment_from_dict(data["branch_selected_adjustment"])
            if data.get("branch_selected_adjustment")
            else None
        ),
        branch_outcomes=[conditional_branch_outcome_from_dict(item) for item in data["branch_outcomes"]],
        notes=list(data["notes"]),
    )
    step.validate()
    return step


def scenario_result_from_dict(data: dict[str, Any]) -> ScenarioResult:
    return ScenarioResult(
        scenario_id=data["scenario_id"],
        assumptions=[assumption_from_dict(item) for item in data["assumptions"]],
        scores=[criterion_score_from_dict(item) for item in data["scores"]],
        weighted_score=data["weighted_score"],
        scenario_confidence=data["scenario_confidence"],
        upside=list(data["upside"]),
        downside=list(data["downside"]),
        bottlenecks=list(data["bottlenecks"]),
        fragile_points=list(data["fragile_points"]),
        hidden_dependencies=list(data["hidden_dependencies"]),
        second_order_effects=list(data["second_order_effects"]),
        risk_map=risk_map_from_dict(data["risk_map"]),
        role_interaction=role_interaction_assessment_from_dict(data["role_interaction"]),
        environment_assessment=environment_assessment_from_dict(data["environment_assessment"]),
        weighted_score_range=uncertainty_range_from_dict(data["weighted_score_range"]),
        projected_signal_window=uncertainty_range_from_dict(data["projected_signal_window"]),
        progression_steps=[scenario_progress_step_from_dict(item) for item in data["progression_steps"]],
        shadow_execution_trace=[shadow_execution_step_from_dict(item) for item in data["shadow_execution_trace"]],
        external_actor_assessment=(
            external_actor_assessment_from_dict(data["external_actor_assessment"])
            if data.get("external_actor_assessment") is not None
            else None
        ),
    )


def comparison_summary_from_dict(data: dict[str, Any]) -> ComparisonSummary:
    return ComparisonSummary(
        ranking=list(data["ranking"]),
        favored_scenario_id=data["favored_scenario_id"],
        main_reason=data["main_reason"],
        confidence_notes=list(data["confidence_notes"]),
        missing_information=list(data["missing_information"]),
    )


def validation_step_from_dict(data: dict[str, Any]) -> ValidationStep:
    return ValidationStep(
        name=data["name"],
        description=data["description"],
        why_this_next=data["why_this_next"],
        success_signal=data["success_signal"],
        failure_signal=data["failure_signal"],
    )


def confidence_band_from_dict(data: dict[str, Any]) -> ConfidenceBand:
    return ConfidenceBand(
        low=data["low"],
        high=data["high"],
        overall_confidence=data["overall_confidence"],
        label=data["label"],
        notes=list(data["notes"]),
    )


def simulation_result_from_dict(data: dict[str, Any]) -> SimulationResultPacket:
    return SimulationResultPacket(
        schema_version=data["schema_version"],
        simulator_version=data["simulator_version"],
        simulation_id=data["simulation_id"],
        evaluated_at=data["evaluated_at"],
        scenario_results=[scenario_result_from_dict(item) for item in data["scenario_results"]],
        comparison=comparison_summary_from_dict(data["comparison"]),
        recommended_validation_step=validation_step_from_dict(data["recommended_validation_step"]),
        confidence_band=confidence_band_from_dict(data["confidence_band"]),
        reasoning_basis=list(data["reasoning_basis"]),
        run_metadata=run_metadata_from_dict(data["run_metadata"]),
        source_packet_lineage_id=data["source_packet_lineage_id"],
        lineage=lineage_record_from_dict(data["lineage"]),
    )


def load_simulation_result(path: str | Path) -> SimulationResultPacket:
    return simulation_result_from_dict(_read_json(path))


def calibration_record_from_dict(data: dict[str, Any]) -> CalibrationRecord:
    record = CalibrationRecord(
        schema_version=data["schema_version"],
        simulation_id=data["simulation_id"],
        scenario_id=data["scenario_id"],
        observed_at=data.get("observed_at"),
        outcome_status=data["outcome_status"],
        recorded_assumptions=[assumption_from_dict(item) for item in data["recorded_assumptions"]],
        predicted_outcome_summary=dict(data["predicted_outcome_summary"]),
        actual_outcome_summary=dict(data["actual_outcome_summary"]),
        delta_notes=list(data["delta_notes"]),
        confidence_adjustment_note=data["confidence_adjustment_note"],
        source_result_lineage_id=data.get("source_result_lineage_id"),
        lineage=lineage_record_from_dict(data["lineage"]) if data.get("lineage") else None,
    )
    record.validate()
    return record


def load_calibration_records(path: str | Path) -> list[CalibrationRecord]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Calibration records JSON document must be an array")
    return [calibration_record_from_dict(item) for item in data]


def observed_outcome_from_dict(data: dict[str, Any]) -> ObservedOutcome:
    outcome = ObservedOutcome(
        schema_version=data["schema_version"],
        simulation_id=data["simulation_id"],
        scenario_id=data["scenario_id"],
        observed_at=data["observed_at"],
        outcome_status=data["outcome_status"],
        actual_outcome_summary=dict(data["actual_outcome_summary"]),
        actor_response_signals=[
            observed_actor_response_signal_from_dict(item)
            for item in data.get("actor_response_signals", [])
        ],
        observation_notes=list(data.get("observation_notes", [])),
        source_observation_ref=data.get("source_observation_ref"),
    )
    outcome.validate()
    return outcome


def observed_actor_response_signal_from_dict(data: dict[str, Any]) -> ObservedActorResponseSignal:
    signal = ObservedActorResponseSignal(
        actor_id=data["actor_id"],
        observed_response_kind=data["observed_response_kind"],
        observed_timing=data["observed_timing"],
        observed_intensity=data["observed_intensity"],
        notes=list(data.get("notes", [])),
    )
    signal.validate()
    return signal


def load_observed_outcomes(path: str | Path) -> list[ObservedOutcome]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Observed outcomes JSON document must be an array")
    return [observed_outcome_from_dict(item) for item in data]
