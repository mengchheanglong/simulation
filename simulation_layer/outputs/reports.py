"""Result composition and report shaping helpers for Simulation Layer v0."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone

from ..contracts import (
    Assumption,
    ComparisonSummary,
    ConfidenceBand,
    LineageRecord,
    SimulationPacket,
    ScenarioResult,
    SimulationResultPacket,
    ValidationStep,
)
from ..scoring.config import BranchScoringConfig


class SimulationResultComposer:
    """Compose Mission Control-friendly result packets from scored scenarios."""

    def __init__(self, simulator_version: str, config: BranchScoringConfig):
        self.simulator_version = simulator_version
        self.config = config

    def compose(
        self,
        packet: SimulationPacket,
        scenario_results: list[ScenarioResult],
        *,
        evaluated_at: str | None = None,
    ) -> SimulationResultPacket:
        ordered_results = sorted(
            scenario_results,
            key=lambda result: (-result.weighted_score, -result.scenario_confidence),
        )
        favored = ordered_results[0]
        result = SimulationResultPacket(
            schema_version="sim.v0.result.1",
            simulator_version=self.simulator_version,
            simulation_id=packet.simulation_id,
            evaluated_at=evaluated_at or datetime.now(timezone.utc).isoformat(),
            scenario_results=ordered_results,
            comparison=self.build_comparison(packet, ordered_results),
            recommended_validation_step=self.build_validation_step(packet, favored),
            confidence_band=self.build_confidence_band(ordered_results),
            reasoning_basis=[
                "Explicit goal packet",
                "Read-only kernel snapshot",
                "Copied-state role projections when provided",
                "Declared scoring framework",
                "Explicit scenario and shared assumptions",
                "Deterministic heuristic branch comparison",
            ],
            run_metadata=replace(packet.run_metadata),
            source_packet_lineage_id=packet.lineage.lineage_id,
            lineage=LineageRecord(
                lineage_id=f"{packet.lineage.lineage_id}.result",
                parent_lineage_id=packet.lineage.lineage_id,
                source_kind="simulation_result",
                source_ref=packet.simulation_id,
            ),
        )
        result.validate_against_packet(packet)
        return result

    def build_comparison(
        self, packet: SimulationPacket, scenario_results: list[ScenarioResult]
    ) -> ComparisonSummary:
        top = scenario_results[0]
        runner_up = scenario_results[1]
        strongest_score = max(top.scores, key=lambda score: score.weighted_value)
        confidence_notes = []
        if top.scenario_confidence < self.config.thresholds.favored_confidence_note_threshold:
            confidence_notes.append("The favored scenario still rests on moderate confidence assumptions.")
        if top.weighted_score - runner_up.weighted_score < self.config.thresholds.ranking_closeness_threshold:
            confidence_notes.append("The top-two scenarios are close enough that a small evidence update could change the ranking.")
        confidence_notes.extend(
            f"{result.scenario_id} confidence is {result.scenario_confidence:.2f}."
            for result in scenario_results
            if result.scenario_confidence < self.config.thresholds.low_assumption_confidence_threshold
        )

        missing_information = []
        for scenario in packet.scenarios:
            for assumption in scenario.assumptions:
                if (
                    assumption.sensitivity == "high"
                    and assumption.confidence < self.config.thresholds.comparison_missing_info_threshold
                ):
                    missing_information.append(
                        f"Evidence for '{assumption.statement}' could materially change the ranking."
                    )
        if not missing_information:
            missing_information.append("Additional market feedback would still improve calibration against reality.")

        return ComparisonSummary(
            ranking=[result.scenario_id for result in scenario_results],
            favored_scenario_id=top.scenario_id,
            main_reason=(
                f"{top.scenario_id} leads because {strongest_score.criterion_label} is its strongest weighted advantage "
                "under the declared scoring framework."
            ),
            confidence_notes=confidence_notes,
            missing_information=missing_information[:5],
        )

    def build_validation_step(self, packet: SimulationPacket, favored_result: ScenarioResult) -> ValidationStep:
        scenario = next(s for s in packet.scenarios if s.scenario_id == favored_result.scenario_id)
        weakest = min(
            scenario.assumptions,
            key=lambda assumption: (assumption.confidence, 0 if assumption.sensitivity == "high" else 1),
        )
        text = " ".join([scenario.name, scenario.hypothesis, *scenario.plan_outline]).lower()
        if "service" in text or "offer" in text:
            description = (
                "Run a narrow buyer-conversation and paid-offer test against the favored scenario's core assumption."
            )
            success_signal = "At least one target user accepts the narrow offer or gives strong buying evidence."
            failure_signal = "Target users reject the offer or the problem intensity appears too weak to monetize."
        elif "tool" in text or "product" in text or "automation" in text:
            description = "Test one thin-slice prototype with a small set of representative users before deeper build-out."
            success_signal = "Users complete the target workflow and confirm the prototype removes meaningful friction."
            failure_signal = "Users do not adopt the workflow or the prototype fails to create enough leverage."
        else:
            description = "Run the smallest external validation loop that directly tests the favored scenario's weakest assumption."
            success_signal = "The test increases confidence in the scenario's key assumption."
            failure_signal = "The test weakens confidence in the scenario's key assumption."

        return ValidationStep(
            name=f"Validate {scenario.name} weakest assumption",
            description=description,
            why_this_next=(
                f"This next step reduces uncertainty around '{weakest.statement}', which remains decision-critical."
            ),
            success_signal=success_signal,
            failure_signal=failure_signal,
        )

    def build_confidence_band(self, scenario_results: list[ScenarioResult]) -> ConfidenceBand:
        confidences = [result.scenario_confidence for result in scenario_results]
        low = round(min(confidences), 4)
        high = round(max(confidences), 4)
        overall = round(sum(confidences) / len(confidences), 4)
        if overall >= 0.8:
            label = "high"
        elif overall >= 0.6:
            label = "medium"
        else:
            label = "low"
        return ConfidenceBand(
            low=low,
            high=high,
            overall_confidence=overall,
            label=label,
            notes=[
                "Confidence is derived from explicit assumption confidence plus review-pressure penalties.",
                "This band expresses model certainty, not real-world truth.",
            ],
        )


def _rank_operator_assumptions(packet: SimulationPacket, favored_scenario_id: str) -> list[dict[str, object]]:
    favored_scenario = next(
        scenario for scenario in packet.scenarios if scenario.scenario_id == favored_scenario_id
    )
    candidate_assumptions: list[tuple[str, Assumption, str | None]] = [
        ("shared", assumption, None) for assumption in packet.shared_assumptions
    ] + [
        ("scenario", assumption, favored_scenario.scenario_id) for assumption in favored_scenario.assumptions
    ]
    ranked = sorted(
        candidate_assumptions,
        key=lambda item: (
            0 if item[1].sensitivity == "high" else 1 if item[1].sensitivity == "medium" else 2,
            item[1].confidence,
            item[1].assumption_id,
        ),
    )
    return [
        {
            "assumption_id": assumption.assumption_id,
            "scope": scope,
            "scenario_id": scenario_id,
            "statement": assumption.statement,
            "confidence": assumption.confidence,
            "sensitivity": assumption.sensitivity,
            "source_type": assumption.source_type,
        }
        for scope, assumption, scenario_id in ranked[:3]
    ]


def build_operator_brief_summary(
    packet: SimulationPacket,
    result: SimulationResultPacket,
) -> dict[str, object]:
    favored = result.scenario_results[0]
    top_watchpoints = build_branch_watchpoints(favored)
    confidence_caveats = list(result.comparison.confidence_notes[:3]) or list(result.confidence_band.notes[:2])
    decision_assumptions = _rank_operator_assumptions(packet, favored.scenario_id)
    decision_reversal_signals = list(result.comparison.missing_information[:3])
    if not decision_reversal_signals:
        decision_reversal_signals = [
            "A decisive evidence update against the favored scenario's key assumptions would change the recommendation."
        ]

    return {
        "decision_question": packet.decision_question,
        "goal_statement": packet.goal.goal_statement,
        "time_horizon": packet.goal.time_horizon,
        "recommended_path": favored.scenario_id,
        "recommended_path_label": next(
            scenario.name for scenario in packet.scenarios if scenario.scenario_id == favored.scenario_id
        ),
        "why_it_wins": result.comparison.main_reason,
        "overall_confidence": result.confidence_band.overall_confidence,
        "confidence_label": result.confidence_band.label,
        "confidence_caveats": confidence_caveats,
        "top_decision_assumptions": decision_assumptions,
        "top_watchpoints": [
            {
                "step_label": item["step_label"],
                "trigger": item["trigger"],
                "projected_risk": item["projected_risk"],
                "recommended_adjustment": item["recommended_adjustment"],
            }
            for item in top_watchpoints[:3]
        ],
        "missing_information": list(result.comparison.missing_information[:3]),
        "decision_reversal_signals": decision_reversal_signals,
        "recommended_validation_step": {
            "name": result.recommended_validation_step.name,
            "description": result.recommended_validation_step.description,
            "why_this_next": result.recommended_validation_step.why_this_next,
        },
        "drilldown_artifacts": [
            "decision_summary.json",
            "risk_review.json",
            "mission_control_bundle.json",
        ],
    }


def build_operator_brief(
    packet: SimulationPacket,
    result: SimulationResultPacket,
) -> dict[str, object]:
    return {
        "schema_version": "sim.v0.operator_brief.1",
        "simulation_id": result.simulation_id,
        "simulator_version": result.simulator_version,
        "evaluated_at": result.evaluated_at,
        "lineage": {
            "source_packet_lineage_id": result.source_packet_lineage_id,
            "result_lineage_id": result.lineage.lineage_id,
        },
        "brief": build_operator_brief_summary(packet, result),
    }


def build_agent_decision_contract(
    packet: SimulationPacket,
    result: SimulationResultPacket,
) -> dict[str, object]:
    brief = build_operator_brief_summary(packet, result)
    favored = result.scenario_results[0]
    strongest = max(favored.scores, key=lambda score: score.weighted_value)

    return {
        "schema_version": "sim.v0.agent_decision_contract.1",
        "simulation_id": result.simulation_id,
        "simulator_version": result.simulator_version,
        "evaluated_at": result.evaluated_at,
        "lineage": {
            "source_packet_lineage_id": result.source_packet_lineage_id,
            "result_lineage_id": result.lineage.lineage_id,
        },
        "decision": {
            "question": brief["decision_question"],
            "recommended_path": brief["recommended_path"],
            "recommended_path_label": brief["recommended_path_label"],
            "overall_confidence": brief["overall_confidence"],
            "confidence_label": brief["confidence_label"],
        },
        "key_reasons": [
            brief["why_it_wins"],
            strongest.rationale,
        ],
        "top_assumptions": [
            {
                "assumption_id": item["assumption_id"],
                "statement": item["statement"],
                "confidence": item["confidence"],
                "sensitivity": item["sensitivity"],
                "scope": item["scope"],
                "scenario_id": item["scenario_id"],
            }
            for item in brief["top_decision_assumptions"]
        ],
        "decision_blockers": [
            {
                "step_label": item["step_label"],
                "trigger": item["trigger"],
                "projected_risk": item["projected_risk"],
                "recommended_adjustment": item["recommended_adjustment"],
            }
            for item in brief["top_watchpoints"]
        ],
        "missing_information": list(brief["missing_information"]),
        "recommended_next_action": {
            "name": brief["recommended_validation_step"]["name"],
            "description": brief["recommended_validation_step"]["description"],
            "why_this_next": brief["recommended_validation_step"]["why_this_next"],
        },
        "stable_artifact_refs": {
            "operator_brief": "operator_brief.json",
            "decision_summary": "decision_summary.json",
            "risk_review": "risk_review.json",
            "mission_control_bundle": "mission_control_bundle.json",
            "calibration_report": "calibration_report.json",
            "decision_change_review": "decision_change_review.json",
        },
    }


def render_operator_brief_markdown(operator_brief: dict[str, object]) -> str:
    brief = operator_brief["brief"]
    recommended_validation_step = brief["recommended_validation_step"]
    top_assumptions = brief["top_decision_assumptions"]
    top_watchpoints = brief["top_watchpoints"]
    missing_information = brief["missing_information"]
    confidence_caveats = brief["confidence_caveats"]

    lines = [
        f"# Operator Brief: {operator_brief['simulation_id']}",
        "",
        f"## Decision",
        f"- Question: {brief['decision_question']}",
        f"- Recommended path: {brief['recommended_path_label']} (`{brief['recommended_path']}`)",
        f"- Why it wins: {brief['why_it_wins']}",
        f"- Confidence: {brief['confidence_label']} ({brief['overall_confidence']:.4f})",
        "",
        "## Confidence Caveats",
    ]
    lines.extend(f"- {item}" for item in confidence_caveats)
    lines.extend(["", "## Decision-Driving Assumptions"])
    lines.extend(
        f"- [{item['sensitivity']}/{item['confidence']:.2f}] {item['statement']}"
        for item in top_assumptions
    )
    lines.extend(["", "## Top Watchpoints"])
    lines.extend(
        f"- {item['step_label']}: {item['recommended_adjustment']}"
        for item in top_watchpoints
    )
    lines.extend(["", "## Missing Information"])
    lines.extend(f"- {item}" for item in missing_information)
    lines.extend(
        [
            "",
            "## Recommended Next Validation Step",
            f"- Name: {recommended_validation_step['name']}",
            f"- Description: {recommended_validation_step['description']}",
            f"- Why this next: {recommended_validation_step['why_this_next']}",
        ]
    )
    return "\n".join(lines) + "\n"


def build_compact_result_report(result: SimulationResultPacket) -> dict[str, object]:
    """Build a compact Mission Control-friendly result artifact."""

    return {
        "schema_version": "sim.v0.result_report.compact.1",
        "simulation_id": result.simulation_id,
        "simulator_version": result.simulator_version,
        "evaluated_at": result.evaluated_at,
        "lineage": {
            "source_packet_lineage_id": result.source_packet_lineage_id,
            "result_lineage_id": result.lineage.lineage_id,
        },
        "favored_scenario_id": result.comparison.favored_scenario_id,
        "ranking": list(result.comparison.ranking),
        "overall_confidence": result.confidence_band.overall_confidence,
        "confidence_label": result.confidence_band.label,
        "main_reason": result.comparison.main_reason,
        "recommended_validation_step": {
            "name": result.recommended_validation_step.name,
            "description": result.recommended_validation_step.description,
            "why_this_next": result.recommended_validation_step.why_this_next,
        },
        "favored_uncertainty_range": {
            "low": result.scenario_results[0].weighted_score_range.low,
            "expected": result.scenario_results[0].weighted_score_range.expected,
            "high": result.scenario_results[0].weighted_score_range.high,
            "label": result.scenario_results[0].weighted_score_range.label,
        },
        "favored_projected_signal_window": {
            "low": result.scenario_results[0].projected_signal_window.low,
            "expected": result.scenario_results[0].projected_signal_window.expected,
            "high": result.scenario_results[0].projected_signal_window.high,
            "unit": result.scenario_results[0].projected_signal_window.unit,
            "label": result.scenario_results[0].projected_signal_window.label,
        },
        "scenario_scoreboard": [
            {
                "scenario_id": item.scenario_id,
                "weighted_score": item.weighted_score,
                "scenario_confidence": item.scenario_confidence,
                "constrained_roles": list(item.role_interaction.constrained_roles),
                "primary_factors": list(item.environment_assessment.primary_factors),
                "primary_external_actors": (
                    list(item.external_actor_assessment.primary_actors)
                    if item.external_actor_assessment is not None
                    else []
                ),
                "ecosystem_volatility": (
                    item.external_actor_assessment.ecosystem_volatility
                    if item.external_actor_assessment is not None
                    else 0.0
                ),
                "primary_actor_response_kinds": (
                    [response.response_kind for response in item.external_actor_assessment.actor_responses[:3]]
                    if item.external_actor_assessment is not None
                    else []
                ),
                "score_range_label": item.weighted_score_range.label,
            }
            for item in result.scenario_results
        ],
    }


def build_verbose_result_report(result: SimulationResultPacket) -> dict[str, object]:
    """Build a verbose operator-facing report artifact from a full result packet."""

    return {
        "schema_version": "sim.v0.result_report.verbose.1",
        "simulation_id": result.simulation_id,
        "simulator_version": result.simulator_version,
        "evaluated_at": result.evaluated_at,
        "lineage": {
            "source_packet_lineage_id": result.source_packet_lineage_id,
            "result_lineage_id": result.lineage.lineage_id,
            "result_parent_lineage_id": result.lineage.parent_lineage_id,
        },
        "comparison": {
            "ranking": list(result.comparison.ranking),
            "favored_scenario_id": result.comparison.favored_scenario_id,
            "main_reason": result.comparison.main_reason,
            "confidence_notes": list(result.comparison.confidence_notes),
            "missing_information": list(result.comparison.missing_information),
        },
        "confidence_band": {
            "low": result.confidence_band.low,
            "high": result.confidence_band.high,
            "overall_confidence": result.confidence_band.overall_confidence,
            "label": result.confidence_band.label,
            "notes": list(result.confidence_band.notes),
        },
        "recommended_validation_step": {
            "name": result.recommended_validation_step.name,
            "description": result.recommended_validation_step.description,
            "why_this_next": result.recommended_validation_step.why_this_next,
            "success_signal": result.recommended_validation_step.success_signal,
            "failure_signal": result.recommended_validation_step.failure_signal,
        },
        "reasoning_basis": list(result.reasoning_basis),
        "scenario_reports": [
            {
                "scenario_id": item.scenario_id,
                "weighted_score": item.weighted_score,
                "scenario_confidence": item.scenario_confidence,
                "upside": list(item.upside),
                "downside": list(item.downside),
                "bottlenecks": list(item.bottlenecks),
                "fragile_points": list(item.fragile_points),
                "hidden_dependencies": list(item.hidden_dependencies),
                "second_order_effects": list(item.second_order_effects),
                "risk_map": {
                    "breaks_first": list(item.risk_map.breaks_first),
                    "uncertainties": list(item.risk_map.uncertainties),
                    "operator_attention_dependencies": list(item.risk_map.operator_attention_dependencies),
                    "lock_in_risks": list(item.risk_map.lock_in_risks),
                    "reversibility_risks": list(item.risk_map.reversibility_risks),
                },
                "role_interaction": {
                    "primary_roles": list(item.role_interaction.primary_roles),
                    "constrained_roles": list(item.role_interaction.constrained_roles),
                    "coordination_cost": item.role_interaction.coordination_cost,
                    "throughput_pressure": item.role_interaction.throughput_pressure,
                    "review_bottleneck": item.role_interaction.review_bottleneck,
                    "interaction_notes": list(item.role_interaction.interaction_notes),
                },
                "environment_assessment": {
                    "primary_factors": list(item.environment_assessment.primary_factors),
                    "external_pressure_score": item.environment_assessment.external_pressure_score,
                    "delay_risk_score": item.environment_assessment.delay_risk_score,
                    "market_signal_clarity": item.environment_assessment.market_signal_clarity,
                    "uncertainty_penalty": item.environment_assessment.uncertainty_penalty,
                    "assessment_notes": list(item.environment_assessment.assessment_notes),
                },
                "external_actor_assessment": (
                    {
                        "primary_actors": list(item.external_actor_assessment.primary_actors),
                        "competition_pressure": item.external_actor_assessment.competition_pressure,
                        "adoption_friction": item.external_actor_assessment.adoption_friction,
                        "ecosystem_support": item.external_actor_assessment.ecosystem_support,
                        "ecosystem_volatility": item.external_actor_assessment.ecosystem_volatility,
                        "actor_responses": [
                            {
                                "actor_id": response.actor_id,
                                "actor_label": response.actor_label,
                                "response_kind": response.response_kind,
                                "effect_direction": response.effect_direction,
                                "response_timing": response.response_timing,
                                "response_intensity": response.response_intensity,
                                "rationale": response.rationale,
                            }
                            for response in item.external_actor_assessment.actor_responses
                        ],
                        "relationship_graph": {
                            "connected_actor_ids": list(item.external_actor_assessment.relationship_graph.connected_actor_ids),
                            "support_edge_count": item.external_actor_assessment.relationship_graph.support_edge_count,
                            "pressure_edge_count": item.external_actor_assessment.relationship_graph.pressure_edge_count,
                            "highest_centrality_actor_ids": list(
                                item.external_actor_assessment.relationship_graph.highest_centrality_actor_ids
                            ),
                            "relationship_edges": [
                                {
                                    "source_actor_id": edge.source_actor_id,
                                    "target_actor_id": edge.target_actor_id,
                                    "relationship_kind": edge.relationship_kind,
                                    "effect_direction": edge.effect_direction,
                                    "strength": edge.strength,
                                    "source_kind": edge.source_kind,
                                    "rationale": edge.rationale,
                                }
                                for edge in item.external_actor_assessment.relationship_graph.relationship_edges
                            ],
                            "graph_notes": list(item.external_actor_assessment.relationship_graph.graph_notes),
                        },
                        "interaction_cycles": [
                            {
                                "cycle_id": cycle.cycle_id,
                                "cycle_index": cycle.cycle_index,
                                "active_actor_ids": list(cycle.active_actor_ids),
                                "interaction_events": [
                                    {
                                        "source_actor_id": event.source_actor_id,
                                        "target_actor_id": event.target_actor_id,
                                        "interaction_kind": event.interaction_kind,
                                        "effect_direction": event.effect_direction,
                                        "intensity": event.intensity,
                                        "rationale": event.rationale,
                                    }
                                    for event in cycle.interaction_events
                                ],
                                "competition_shift": cycle.competition_shift,
                                "adoption_shift": cycle.adoption_shift,
                                "support_shift": cycle.support_shift,
                                "volatility": cycle.volatility,
                                "notes": list(cycle.notes),
                            }
                            for cycle in item.external_actor_assessment.interaction_cycles
                        ],
                        "assessment_notes": list(item.external_actor_assessment.assessment_notes),
                    }
                    if item.external_actor_assessment is not None
                    else None
                ),
                "weighted_score_range": {
                    "low": item.weighted_score_range.low,
                    "expected": item.weighted_score_range.expected,
                    "high": item.weighted_score_range.high,
                    "unit": item.weighted_score_range.unit,
                    "label": item.weighted_score_range.label,
                    "notes": list(item.weighted_score_range.notes),
                },
                "projected_signal_window": {
                    "low": item.projected_signal_window.low,
                    "expected": item.projected_signal_window.expected,
                    "high": item.projected_signal_window.high,
                    "unit": item.projected_signal_window.unit,
                    "label": item.projected_signal_window.label,
                    "notes": list(item.projected_signal_window.notes),
                },
                "progression_steps": [
            {
                "step_id": step.step_id,
                        "label": step.label,
                        "phase_index": step.phase_index,
                        "timing_range": {
                            "low": step.timing_range.low,
                            "expected": step.timing_range.expected,
                            "high": step.timing_range.high,
                            "unit": step.timing_range.unit,
                            "label": step.timing_range.label,
                            "notes": list(step.timing_range.notes),
                        },
                        "gating_factor": step.gating_factor,
                        "uncertainty_note": step.uncertainty_note,
                    }
                    for step in item.progression_steps
                ],
                "shadow_execution_trace": [
                    {
                        "step_id": step.step_id,
                        "label": step.label,
                        "phase_index": step.phase_index,
                        "step_type": step.step_type,
                        "cumulative_progress": step.cumulative_progress,
                        "cumulative_learning": step.cumulative_learning,
                        "cumulative_risk": step.cumulative_risk,
                        "cumulative_decision_debt": step.cumulative_decision_debt,
                        "confidence_after_step": step.confidence_after_step,
                        "signal_reached": step.signal_reached,
                        "phase_adaptation_status": step.phase_adaptation_status,
                        "branch_selected_adjustment": (
                            {
                                "source_step_id": step.branch_selected_adjustment.source_step_id,
                                "selected_branch_kind": step.branch_selected_adjustment.selected_branch_kind,
                                "adaptation_status": step.branch_selected_adjustment.adaptation_status,
                                "next_step_modifier": {
                                    "progress_delta": step.branch_selected_adjustment.next_step_modifier.progress_delta,
                                    "learning_delta": step.branch_selected_adjustment.next_step_modifier.learning_delta,
                                    "risk_delta": step.branch_selected_adjustment.next_step_modifier.risk_delta,
                                    "decision_debt_delta": step.branch_selected_adjustment.next_step_modifier.decision_debt_delta,
                                    "confidence_delta": step.branch_selected_adjustment.next_step_modifier.confidence_delta,
                                    "rationale": step.branch_selected_adjustment.next_step_modifier.rationale,
                                },
                                "selection_rationale": step.branch_selected_adjustment.selection_rationale,
                            }
                            if step.branch_selected_adjustment
                            else None
                        ),
                        "branch_outcomes": [
                            {
                                "branch_kind": branch.branch_kind,
                                "trigger": branch.trigger,
                                "projected_progress": branch.projected_progress,
                                "projected_learning": branch.projected_learning,
                                "projected_risk": branch.projected_risk,
                                "projected_decision_debt": branch.projected_decision_debt,
                                "projected_confidence": branch.projected_confidence,
                                "recommended_adjustment": branch.recommended_adjustment,
                            }
                            for branch in step.branch_outcomes
                        ],
                        "notes": list(step.notes),
                    }
                    for step in item.shadow_execution_trace
                ],
                "criteria": [
                    {
                        "criterion_id": score.criterion_id,
                        "criterion_label": score.criterion_label,
                        "value": score.value,
                        "weighted_value": score.weighted_value,
                        "rationale": score.rationale,
                    }
                    for score in item.scores
                ],
            }
            for item in result.scenario_results
        ],
    }


def build_branch_watchpoints(favored: ScenarioResult) -> list[dict[str, object]]:
    watchpoints: list[dict[str, object]] = []
    for step in favored.shadow_execution_trace:
        for branch in step.branch_outcomes:
            if branch.branch_kind == "assumption_failure":
                watchpoints.append(
                    {
                        "step_id": step.step_id,
                        "phase_index": step.phase_index,
                        "step_label": step.label,
                        "branch_kind": branch.branch_kind,
                        "trigger": branch.trigger,
                        "projected_risk": branch.projected_risk,
                        "projected_confidence": branch.projected_confidence,
                        "recommended_adjustment": branch.recommended_adjustment,
                    }
                )
    watchpoints.sort(key=lambda item: (-float(item["projected_risk"]), float(item["projected_confidence"])))
    return watchpoints[:3]


def build_phase_adaptation_overview(favored: ScenarioResult) -> dict[str, object]:
    applied_count = sum(1 for step in favored.shadow_execution_trace if step.phase_adaptation_status == "applied")
    capped_count = sum(1 for step in favored.shadow_execution_trace if step.phase_adaptation_status == "capped")
    queued_adjustments = []
    for step in favored.shadow_execution_trace:
        adjustment = step.branch_selected_adjustment
        if adjustment is None:
            continue
        queued_adjustments.append(
            {
                "source_step_id": adjustment.source_step_id,
                "selected_branch_kind": adjustment.selected_branch_kind,
                "adaptation_status": adjustment.adaptation_status,
                "progress_delta": adjustment.next_step_modifier.progress_delta,
                "risk_delta": adjustment.next_step_modifier.risk_delta,
                "confidence_delta": adjustment.next_step_modifier.confidence_delta,
                "selection_rationale": adjustment.selection_rationale,
            }
        )
    return {
        "applied_phase_count": applied_count,
        "capped_phase_count": capped_count,
        "queued_adjustments": queued_adjustments[:3],
    }


def build_decision_summary_view(result: SimulationResultPacket) -> dict[str, object]:
    """Build a direct decision-oriented Mission Control view."""

    favored = result.scenario_results[0]
    strongest = max(favored.scores, key=lambda score: score.weighted_value)
    weakest = min(favored.scores, key=lambda score: score.value)
    return {
        "schema_version": "sim.v0.mission_control.decision_summary.1",
        "simulation_id": result.simulation_id,
        "evaluated_at": result.evaluated_at,
        "lineage": {
            "source_packet_lineage_id": result.source_packet_lineage_id,
            "result_lineage_id": result.lineage.lineage_id,
        },
        "favored_scenario_id": result.comparison.favored_scenario_id,
        "ranking": list(result.comparison.ranking),
        "decision_summary": {
            "recommended_path": favored.scenario_id,
            "main_reason": result.comparison.main_reason,
            "overall_confidence": result.confidence_band.overall_confidence,
            "confidence_label": result.confidence_band.label,
        },
        "decision_anchors": {
            "strongest_criterion": {
                "criterion_id": strongest.criterion_id,
                "criterion_label": strongest.criterion_label,
                "weighted_value": strongest.weighted_value,
                "rationale": strongest.rationale,
            },
            "watch_criterion": {
                "criterion_id": weakest.criterion_id,
                "criterion_label": weakest.criterion_label,
                "value": weakest.value,
                "rationale": weakest.rationale,
            },
        },
        "role_interaction": {
            "primary_roles": list(favored.role_interaction.primary_roles),
            "constrained_roles": list(favored.role_interaction.constrained_roles),
            "coordination_cost": favored.role_interaction.coordination_cost,
            "throughput_pressure": favored.role_interaction.throughput_pressure,
            "review_bottleneck": favored.role_interaction.review_bottleneck,
        },
        "environment_assessment": {
            "primary_factors": list(favored.environment_assessment.primary_factors),
            "external_pressure_score": favored.environment_assessment.external_pressure_score,
            "delay_risk_score": favored.environment_assessment.delay_risk_score,
            "market_signal_clarity": favored.environment_assessment.market_signal_clarity,
            "uncertainty_penalty": favored.environment_assessment.uncertainty_penalty,
        },
        "external_actor_assessment": (
            {
                "primary_actors": list(favored.external_actor_assessment.primary_actors),
                "competition_pressure": favored.external_actor_assessment.competition_pressure,
                "adoption_friction": favored.external_actor_assessment.adoption_friction,
                "ecosystem_support": favored.external_actor_assessment.ecosystem_support,
                "ecosystem_volatility": favored.external_actor_assessment.ecosystem_volatility,
                "actor_responses": [
                    {
                        "actor_id": response.actor_id,
                        "actor_label": response.actor_label,
                        "response_kind": response.response_kind,
                        "effect_direction": response.effect_direction,
                        "response_timing": response.response_timing,
                        "response_intensity": response.response_intensity,
                    }
                    for response in favored.external_actor_assessment.actor_responses
                ],
                "interaction_cycle_kinds": sorted(
                    {
                        event.interaction_kind
                        for cycle in favored.external_actor_assessment.interaction_cycles
                        for event in cycle.interaction_events
                    }
                ),
                "relationship_edge_count": len(
                    favored.external_actor_assessment.relationship_graph.relationship_edges
                ),
                "support_edge_count": favored.external_actor_assessment.relationship_graph.support_edge_count,
                "pressure_edge_count": favored.external_actor_assessment.relationship_graph.pressure_edge_count,
                "highest_centrality_actor_ids": list(
                    favored.external_actor_assessment.relationship_graph.highest_centrality_actor_ids
                ),
                "relationship_kinds": sorted(
                    {
                        edge.relationship_kind
                        for edge in favored.external_actor_assessment.relationship_graph.relationship_edges
                    }
                ),
            }
            if favored.external_actor_assessment is not None
            else None
        ),
        "weighted_score_range": {
            "low": favored.weighted_score_range.low,
            "expected": favored.weighted_score_range.expected,
            "high": favored.weighted_score_range.high,
            "label": favored.weighted_score_range.label,
        },
        "projected_signal_window": {
            "low": favored.projected_signal_window.low,
            "expected": favored.projected_signal_window.expected,
            "high": favored.projected_signal_window.high,
            "unit": favored.projected_signal_window.unit,
            "label": favored.projected_signal_window.label,
        },
        "phase_adaptation_overview": build_phase_adaptation_overview(favored),
        "branch_watchpoints": build_branch_watchpoints(favored),
        "missing_information": list(result.comparison.missing_information),
        "recommended_validation_step": {
            "name": result.recommended_validation_step.name,
            "description": result.recommended_validation_step.description,
            "why_this_next": result.recommended_validation_step.why_this_next,
        },
    }


def build_risk_review_view(result: SimulationResultPacket) -> dict[str, object]:
    """Build a cross-scenario risk review Mission Control view."""

    return {
        "schema_version": "sim.v0.mission_control.risk_review.1",
        "simulation_id": result.simulation_id,
        "evaluated_at": result.evaluated_at,
        "lineage": {
            "source_packet_lineage_id": result.source_packet_lineage_id,
            "result_lineage_id": result.lineage.lineage_id,
        },
        "confidence_band": {
            "low": result.confidence_band.low,
            "high": result.confidence_band.high,
            "overall_confidence": result.confidence_band.overall_confidence,
            "label": result.confidence_band.label,
        },
        "scenario_risk_reviews": [
            {
                "scenario_id": item.scenario_id,
                "weighted_score": item.weighted_score,
                "scenario_confidence": item.scenario_confidence,
                "primary_roles": list(item.role_interaction.primary_roles),
                "constrained_roles": list(item.role_interaction.constrained_roles),
                "coordination_cost": item.role_interaction.coordination_cost,
                "throughput_pressure": item.role_interaction.throughput_pressure,
                "review_bottleneck": item.role_interaction.review_bottleneck,
                "primary_factors": list(item.environment_assessment.primary_factors),
                "external_pressure_score": item.environment_assessment.external_pressure_score,
                "delay_risk_score": item.environment_assessment.delay_risk_score,
                "primary_external_actors": (
                    list(item.external_actor_assessment.primary_actors)
                    if item.external_actor_assessment is not None
                    else []
                ),
                "competition_pressure": (
                    item.external_actor_assessment.competition_pressure
                    if item.external_actor_assessment is not None
                    else 0.0
                ),
                "adoption_friction": (
                    item.external_actor_assessment.adoption_friction
                    if item.external_actor_assessment is not None
                    else 0.0
                ),
                "ecosystem_volatility": (
                    item.external_actor_assessment.ecosystem_volatility
                    if item.external_actor_assessment is not None
                    else 0.0
                ),
                "actor_responses": (
                    [
                        {
                            "actor_id": response.actor_id,
                            "actor_label": response.actor_label,
                            "response_kind": response.response_kind,
                            "effect_direction": response.effect_direction,
                            "response_timing": response.response_timing,
                            "response_intensity": response.response_intensity,
                        }
                        for response in item.external_actor_assessment.actor_responses
                    ]
                    if item.external_actor_assessment is not None
                    else []
                ),
                "interaction_kinds": (
                    sorted(
                        {
                            event.interaction_kind
                            for cycle in item.external_actor_assessment.interaction_cycles
                            for event in cycle.interaction_events
                        }
                    )
                    if item.external_actor_assessment is not None
                    else []
                ),
                "relationship_edge_count": (
                    len(item.external_actor_assessment.relationship_graph.relationship_edges)
                    if item.external_actor_assessment is not None
                    else 0
                ),
                "support_edge_count": (
                    item.external_actor_assessment.relationship_graph.support_edge_count
                    if item.external_actor_assessment is not None
                    else 0
                ),
                "pressure_edge_count": (
                    item.external_actor_assessment.relationship_graph.pressure_edge_count
                    if item.external_actor_assessment is not None
                    else 0
                ),
                "highest_centrality_actor_ids": (
                    list(item.external_actor_assessment.relationship_graph.highest_centrality_actor_ids)
                    if item.external_actor_assessment is not None
                    else []
                ),
                "projected_signal_window": {
                    "low": item.projected_signal_window.low,
                    "expected": item.projected_signal_window.expected,
                    "high": item.projected_signal_window.high,
                    "unit": item.projected_signal_window.unit,
                    "label": item.projected_signal_window.label,
                },
                "breaks_first": list(item.risk_map.breaks_first),
                "uncertainties": list(item.risk_map.uncertainties),
                "lock_in_risks": list(item.risk_map.lock_in_risks),
                "operator_attention_dependencies": list(item.risk_map.operator_attention_dependencies),
                "fragile_points": list(item.fragile_points),
                "bottlenecks": list(item.bottlenecks),
            }
            for item in result.scenario_results
        ],
        "global_watchpoints": list(result.comparison.confidence_notes),
    }


def build_calibration_follow_up_view(calibration_report: dict[str, object]) -> dict[str, object]:
    """Build a Mission Control follow-up view from a calibration report."""

    metrics = calibration_report["metrics"]
    recurring_patterns = calibration_report["recurring_miss_patterns"]
    recommendations = calibration_report["recommendations"]
    return {
        "schema_version": "sim.v0.mission_control.calibration_follow_up.1",
        "generated_at": calibration_report["generated_at"],
        "lineage": dict(calibration_report["lineage"]),
        "observed_records": calibration_report["observed_records"],
        "calibration_readiness": dict(calibration_report["calibration_readiness"]),
        "calibration_health": {
            "mean_absolute_score_error": metrics["mean_absolute_score_error"],
            "mean_absolute_evidence_gap": metrics["mean_absolute_evidence_gap"],
            "invalidated_rate": metrics["invalidated_rate"],
            "partial_rate": metrics["partial_rate"],
        },
        "actor_response_health": {
            "observed_actor_response_records": metrics["observed_actor_response_records"],
            "actor_response_kind_match_rate": metrics["actor_response_kind_match_rate"],
            "actor_response_timing_match_rate": metrics["actor_response_timing_match_rate"],
            "mean_actor_response_intensity_gap": metrics["mean_actor_response_intensity_gap"],
        },
        "mismatch_breakdown": dict(calibration_report["mismatch_breakdown"]),
        "priority_patterns": list(recurring_patterns[:3]),
        "follow_up_actions": list(recommendations[:3]),
        "review_targets": {
            "worst_calibrated_scenarios": list(calibration_report["worst_calibrated_scenarios"]),
            "best_calibrated_scenarios": list(calibration_report["best_calibrated_scenarios"]),
        },
    }
