"""Deterministic bounded shadow execution over scenario progression steps."""

from __future__ import annotations

from ..contracts import (
    BranchConditionedModifier,
    BranchSelectedPhaseAdjustment,
    ConditionalBranchOutcome,
    EnvironmentAssessment,
    ExternalActorAssessment,
    RoleInteractionAssessment,
    Assumption,
    ScenarioPacket,
    ScenarioProgressStep,
    ShadowExecutionStep,
)


class ShadowExecutionModel:
    """Project simple cumulative execution state across bounded scenario phases."""

    def build_trace(
        self,
        scenario: ScenarioPacket,
        progression_steps: list[ScenarioProgressStep],
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
        external_actor_assessment: ExternalActorAssessment | None = None,
        *,
        initial_confidence: float,
    ) -> list[ShadowExecutionStep]:
        progress = 0.0
        learning = 0.0
        risk = min(10.0, 1.5 + (role_interaction.throughput_pressure * 0.18))
        decision_debt = min(10.0, 1.0 + (environment_assessment.delay_risk_score * 0.15))
        confidence = initial_confidence
        trace: list[ShadowExecutionStep] = []
        pending_modifier = self.zero_modifier()
        pending_status = "none"
        pending_source_step_id: str | None = None
        pending_branch_kind: str | None = None
        total_steps = len(progression_steps)

        for index, step in enumerate(progression_steps, start=1):
            step_type = self.classify_step(step.label)
            deltas = self.step_deltas(
                step_type,
                role_interaction=role_interaction,
                environment_assessment=environment_assessment,
            )
            adapted_deltas = self.apply_phase_modifier(deltas, pending_modifier)
            progress = min(10.0, progress + adapted_deltas["progress"])
            learning = min(10.0, learning + adapted_deltas["learning"])
            risk = max(0.0, min(10.0, risk + adapted_deltas["risk"]))
            decision_debt = max(0.0, min(10.0, decision_debt + adapted_deltas["decision_debt"]))
            confidence = max(
                0.05,
                min(
                    0.95,
                    confidence
                    + adapted_deltas["confidence"]
                    - (environment_assessment.uncertainty_penalty * 0.003)
                    - (len(role_interaction.constrained_roles) * 0.01),
                ),
            )
            signal_reached = progress >= 4.5 or learning >= 4.5
            branch_outcomes = self.branch_outcomes(
                scenario,
                step,
                step_type,
                progress=progress,
                learning=learning,
                risk=risk,
                decision_debt=decision_debt,
                confidence=confidence,
                role_interaction=role_interaction,
                environment_assessment=environment_assessment,
                external_actor_assessment=external_actor_assessment,
                signal_reached=signal_reached,
            )
            branch_selected_adjustment = self.select_phase_adjustment(
                step,
                branch_outcomes,
                progress=progress,
                learning=learning,
                risk=risk,
                decision_debt=decision_debt,
                confidence=confidence,
                signal_reached=signal_reached,
                is_last_step=index == total_steps,
                external_actor_assessment=external_actor_assessment,
            )
            trace.append(
                ShadowExecutionStep(
                    step_id=step.step_id,
                    label=step.label,
                    phase_index=step.phase_index,
                    step_type=step_type,
                    cumulative_progress=round(progress, 4),
                    cumulative_learning=round(learning, 4),
                    cumulative_risk=round(risk, 4),
                    cumulative_decision_debt=round(decision_debt, 4),
                    confidence_after_step=round(confidence, 4),
                    signal_reached=signal_reached,
                    phase_adaptation_status=pending_status,
                    branch_selected_adjustment=branch_selected_adjustment,
                    branch_outcomes=branch_outcomes,
                    notes=self.step_notes(
                        step,
                        step_type,
                        role_interaction,
                        environment_assessment,
                        external_actor_assessment,
                        signal_reached,
                        phase_adaptation_status=pending_status,
                        pending_source_step_id=pending_source_step_id,
                        pending_branch_kind=pending_branch_kind,
                    ),
                )
            )
            if branch_selected_adjustment is None:
                pending_modifier = self.zero_modifier()
                pending_status = "none"
                pending_source_step_id = None
                pending_branch_kind = None
            else:
                pending_modifier = branch_selected_adjustment.next_step_modifier
                pending_status = branch_selected_adjustment.adaptation_status
                pending_source_step_id = branch_selected_adjustment.source_step_id
                pending_branch_kind = branch_selected_adjustment.selected_branch_kind
        return trace

    def zero_modifier(self) -> BranchConditionedModifier:
        return BranchConditionedModifier(
            progress_delta=0.0,
            learning_delta=0.0,
            risk_delta=0.0,
            decision_debt_delta=0.0,
            confidence_delta=0.0,
            rationale="No adaptive carryover from the prior phase.",
        )

    def apply_phase_modifier(
        self,
        deltas: dict[str, float],
        modifier: BranchConditionedModifier,
    ) -> dict[str, float]:
        return {
            "progress": self.cap_delta(deltas["progress"] + modifier.progress_delta, minimum=-0.8, maximum=2.5),
            "learning": self.cap_delta(deltas["learning"] + modifier.learning_delta, minimum=-0.8, maximum=2.5),
            "risk": self.cap_delta(deltas["risk"] + modifier.risk_delta, minimum=-1.2, maximum=1.6),
            "decision_debt": self.cap_delta(
                deltas["decision_debt"] + modifier.decision_debt_delta,
                minimum=-1.4,
                maximum=1.6,
            ),
            "confidence": self.cap_delta(deltas["confidence"] + modifier.confidence_delta, minimum=-0.14, maximum=0.14),
        }

    def cap_delta(self, value: float, *, minimum: float, maximum: float) -> float:
        return max(minimum, min(maximum, value))

    def select_phase_adjustment(
        self,
        step: ScenarioProgressStep,
        branch_outcomes: list[ConditionalBranchOutcome],
        *,
        progress: float,
        learning: float,
        risk: float,
        decision_debt: float,
        confidence: float,
        signal_reached: bool,
        is_last_step: bool,
        external_actor_assessment: ExternalActorAssessment | None,
    ) -> BranchSelectedPhaseAdjustment | None:
        if is_last_step:
            return None

        early_signal = next(branch for branch in branch_outcomes if branch.branch_kind == "early_signal")
        assumption_failure = next(
            branch for branch in branch_outcomes if branch.branch_kind == "assumption_failure"
        )

        if risk >= 6.4 or confidence <= 0.5 or decision_debt >= 6.1:
            selected = assumption_failure
            selection_rationale = "Defensive adaptation is selected because risk, debt, or confidence crossed a control threshold."
        elif signal_reached or (confidence >= 0.66 and risk <= 5.8):
            selected = early_signal
            selection_rationale = "Signal-positive adaptation is selected to convert early evidence into focused momentum."
        else:
            early_score = (
                (early_signal.projected_progress - progress)
                + (early_signal.projected_learning - learning)
                - max(0.0, early_signal.projected_risk - risk)
            )
            failure_score = (
                (assumption_failure.projected_learning - learning)
                - max(0.0, assumption_failure.projected_risk - risk)
                - max(0.0, progress - assumption_failure.projected_progress)
            )
            if early_score >= failure_score:
                selected = early_signal
                selection_rationale = "Early-signal adaptation wins the neutral tie-break on projected net momentum."
            else:
                selected = assumption_failure
                selection_rationale = "Assumption-repair adaptation wins the neutral tie-break on projected downside containment."

        modifier, adaptation_status = self.build_next_step_modifier(
            selected,
            progress=progress,
            learning=learning,
            risk=risk,
            decision_debt=decision_debt,
            confidence=confidence,
            external_actor_assessment=external_actor_assessment,
        )
        return BranchSelectedPhaseAdjustment(
            source_step_id=step.step_id,
            selected_branch_kind=selected.branch_kind,
            adaptation_status=adaptation_status,
            next_step_modifier=modifier,
            selection_rationale=selection_rationale,
        )

    def build_next_step_modifier(
        self,
        selected: ConditionalBranchOutcome,
        *,
        progress: float,
        learning: float,
        risk: float,
        decision_debt: float,
        confidence: float,
        external_actor_assessment: ExternalActorAssessment | None,
    ) -> tuple[BranchConditionedModifier, str]:
        raw_progress_delta = (selected.projected_progress - progress) * 0.3
        raw_learning_delta = (selected.projected_learning - learning) * 0.3
        raw_risk_delta = (selected.projected_risk - risk) * 0.35
        raw_debt_delta = (selected.projected_decision_debt - decision_debt) * 0.35
        raw_confidence_delta = (selected.projected_confidence - confidence) * 0.25

        if external_actor_assessment is not None:
            raw_progress_delta -= external_actor_assessment.adoption_friction * 0.015
            raw_learning_delta += external_actor_assessment.ecosystem_support * 0.01
            raw_risk_delta += external_actor_assessment.competition_pressure * 0.02
            raw_debt_delta += external_actor_assessment.adoption_friction * 0.015
            raw_confidence_delta += (
                (external_actor_assessment.ecosystem_support * 0.004)
                - (external_actor_assessment.competition_pressure * 0.005)
                - (external_actor_assessment.adoption_friction * 0.004)
                - (external_actor_assessment.ecosystem_volatility * 0.003)
            )

        progress_delta = self.cap_delta(raw_progress_delta, minimum=-1.0, maximum=1.0)
        learning_delta = self.cap_delta(raw_learning_delta, minimum=-1.0, maximum=1.0)
        risk_delta = self.cap_delta(raw_risk_delta, minimum=-1.0, maximum=1.0)
        debt_delta = self.cap_delta(raw_debt_delta, minimum=-1.0, maximum=1.0)
        confidence_delta = self.cap_delta(raw_confidence_delta, minimum=-0.2, maximum=0.2)

        uncapped_values = (
            raw_progress_delta,
            raw_learning_delta,
            raw_risk_delta,
            raw_debt_delta,
            raw_confidence_delta,
        )
        capped_values = (
            progress_delta,
            learning_delta,
            risk_delta,
            debt_delta,
            confidence_delta,
        )
        if all(abs(value) < 1e-9 for value in capped_values):
            status = "none"
        elif any(abs(raw - capped) > 1e-9 for raw, capped in zip(uncapped_values, capped_values)):
            status = "capped"
        else:
            status = "applied"

        modifier = BranchConditionedModifier(
            progress_delta=round(progress_delta, 4),
            learning_delta=round(learning_delta, 4),
            risk_delta=round(risk_delta, 4),
            decision_debt_delta=round(debt_delta, 4),
            confidence_delta=round(confidence_delta, 4),
            rationale=(
                f"Next phase receives a bounded carryover from the {selected.branch_kind} branch projection."
            ),
        )
        return modifier, status

    def classify_step(self, label: str) -> str:
        text = label.lower()
        if any(word in text for word in {"interview", "research", "buyer", "discover"}):
            return "research"
        if any(word in text for word in {"offer", "service", "sell", "deliver"}):
            return "service"
        if any(word in text for word in {"build", "prototype", "tool", "automation"}):
            return "build"
        if any(word in text for word in {"test", "validate", "pilot"}):
            return "validation"
        return "general"

    def step_deltas(
        self,
        step_type: str,
        *,
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
    ) -> dict[str, float]:
        pressure = environment_assessment.external_pressure_score * 0.05
        delay = environment_assessment.delay_risk_score * 0.04
        role_drag = len(role_interaction.constrained_roles) * 0.08

        if step_type == "research":
            return {
                "progress": 1.1 - pressure,
                "learning": 2.1 - delay,
                "risk": 0.1 + pressure,
                "decision_debt": -0.2,
                "confidence": 0.05,
            }
        if step_type == "service":
            return {
                "progress": 1.8 - pressure - role_drag,
                "learning": 1.2,
                "risk": 0.35 + pressure,
                "decision_debt": 0.3 + delay,
                "confidence": 0.02,
            }
        if step_type == "build":
            return {
                "progress": 1.5 - delay - role_drag,
                "learning": 0.9,
                "risk": 0.45 + pressure,
                "decision_debt": 0.35 + delay,
                "confidence": 0.01,
            }
        if step_type == "validation":
            return {
                "progress": 1.0,
                "learning": 1.5 - pressure,
                "risk": -0.2,
                "decision_debt": -0.35,
                "confidence": 0.04,
            }
        return {
            "progress": 1.0 - pressure,
            "learning": 1.0 - delay,
            "risk": 0.15 + pressure,
            "decision_debt": 0.1 + delay,
            "confidence": 0.01,
        }

    def step_notes(
        self,
        step: ScenarioProgressStep,
        step_type: str,
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
        external_actor_assessment: ExternalActorAssessment | None,
        signal_reached: bool,
        *,
        phase_adaptation_status: str,
        pending_source_step_id: str | None,
        pending_branch_kind: str | None,
    ) -> list[str]:
        notes = [f"Step type: {step_type}."]
        notes.append(step.uncertainty_note)
        if external_actor_assessment is not None and external_actor_assessment.primary_actors:
            notes.append(
                f"External actor preview is active for: {', '.join(external_actor_assessment.primary_actors)}."
            )
        if phase_adaptation_status != "none" and pending_source_step_id and pending_branch_kind:
            notes.append(
                f"Adaptive carryover ({phase_adaptation_status}) applied from {pending_source_step_id} via {pending_branch_kind}."
            )
        if role_interaction.constrained_roles:
            notes.append("Constrained roles can slow this phase.")
        if environment_assessment.delay_risk_score >= 6.0:
            notes.append("Delay pressure can widen this phase's timing window.")
        if external_actor_assessment is not None:
            if external_actor_assessment.competition_pressure >= 5.5:
                notes.append("Competitive external actors increase pressure on this phase.")
            if external_actor_assessment.adoption_friction >= 5.5:
                notes.append("External adoption friction can slow follow-through after this phase.")
            if external_actor_assessment.ecosystem_support >= 5.5:
                notes.append("Supportive external actors can strengthen momentum after this phase.")
            if external_actor_assessment.ecosystem_volatility >= 5.5:
                notes.append("Actor-society volatility can amplify ecosystem movement after this phase.")
            near_term_response_kinds = [
                response.response_kind
                for response in external_actor_assessment.actor_responses
                if response.response_timing in {"immediate", "near_term"}
            ]
            if near_term_response_kinds:
                notes.append(
                    "Bounded actor responses in play: " + ", ".join(near_term_response_kinds[:3]) + "."
                )
            if external_actor_assessment.interaction_cycles:
                interaction_kinds = [
                    event.interaction_kind
                    for cycle in external_actor_assessment.interaction_cycles
                    for event in cycle.interaction_events
                ]
                if interaction_kinds:
                    notes.append(
                        "Actor-society interactions in play: "
                        + ", ".join(sorted(dict.fromkeys(interaction_kinds))[:3])
                        + "."
                    )
        if signal_reached:
            notes.append("This phase reaches a meaningful internal signal threshold.")
        return notes

    def branch_outcomes(
        self,
        scenario: ScenarioPacket,
        step: ScenarioProgressStep,
        step_type: str,
        *,
        progress: float,
        learning: float,
        risk: float,
        decision_debt: float,
        confidence: float,
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
        external_actor_assessment: ExternalActorAssessment | None,
        signal_reached: bool,
    ) -> list[ConditionalBranchOutcome]:
        weakest_assumption = self.weakest_assumption(scenario.assumptions)
        pressure = environment_assessment.external_pressure_score
        delay = environment_assessment.delay_risk_score
        role_drag = len(role_interaction.constrained_roles)
        clarity = environment_assessment.market_signal_clarity
        competition_pressure = external_actor_assessment.competition_pressure if external_actor_assessment else 0.0
        adoption_friction = external_actor_assessment.adoption_friction if external_actor_assessment else 0.0
        ecosystem_support = external_actor_assessment.ecosystem_support if external_actor_assessment else 0.0
        ecosystem_volatility = external_actor_assessment.ecosystem_volatility if external_actor_assessment else 0.0
        near_term_pressure = 0.0
        near_term_support = 0.0
        if external_actor_assessment is not None:
            for response in external_actor_assessment.actor_responses:
                if response.response_timing not in {"immediate", "near_term"}:
                    continue
                if response.effect_direction in {"pressure", "constraint"}:
                    near_term_pressure += response.response_intensity
                elif response.effect_direction == "support":
                    near_term_support += response.response_intensity

        early_progress_bonus = 0.7 + (0.08 * clarity) - (0.04 * role_drag) + (0.04 * ecosystem_support) - (0.03 * adoption_friction) + (0.012 * near_term_support) - (0.01 * near_term_pressure) - (0.01 * ecosystem_volatility)
        early_learning_bonus = 0.6 + (0.05 * clarity) + (0.02 * ecosystem_support) + (0.008 * near_term_pressure) + (0.006 * ecosystem_volatility)
        early_risk_reduction = 0.35 + (0.03 * clarity) + (0.02 * ecosystem_support) - (0.015 * competition_pressure) - (0.008 * near_term_pressure) - (0.006 * ecosystem_volatility)
        early_debt_reduction = 0.45 + (0.03 * max(0.0, 10.0 - delay)) + (0.015 * ecosystem_support) - (0.02 * adoption_friction) + (0.01 * near_term_support) - (0.005 * ecosystem_volatility)
        early_confidence_bonus = 0.05 + (0.006 * clarity) + (0.003 * ecosystem_support) - (0.004 * competition_pressure) + (0.0015 * near_term_support) - (0.0015 * near_term_pressure) - (0.0015 * ecosystem_volatility)

        failure_progress_penalty = 0.85 + (0.06 * pressure) + (0.04 * role_drag) + (0.035 * competition_pressure) + (0.03 * adoption_friction) + (0.012 * near_term_pressure) + (0.01 * ecosystem_volatility)
        failure_learning_bonus = 0.25 + (0.03 * delay)
        failure_risk_penalty = 0.8 + (0.05 * pressure) + (0.04 * competition_pressure) + (0.015 * near_term_pressure) + (0.012 * ecosystem_volatility)
        failure_debt_penalty = 0.75 + (0.04 * delay) + (0.03 * adoption_friction) + (0.01 * near_term_pressure) + (0.008 * ecosystem_volatility)
        failure_confidence_penalty = 0.11 + (0.04 * (1.0 - weakest_assumption.confidence)) + (0.01 * competition_pressure) + (0.002 * near_term_pressure) + (0.002 * ecosystem_volatility)

        if step_type in {"research", "validation"}:
            early_adjustment = "Tighten scope and run an external validation loop before broadening the plan."
        elif step_type == "service":
            early_adjustment = "Convert the early signal into one narrow repeatable offer before adding more delivery paths."
        else:
            early_adjustment = "Freeze scope and validate the strongest signal before committing more build effort."
        if external_actor_assessment is not None and ecosystem_support >= 5.5:
            early_adjustment += " Use supportive external actor momentum while it remains favorable."

        if step_type == "build":
            failure_adjustment = "Pause deeper build-out and retest the weakest assumption with a thinner manual path."
        elif step_type == "service":
            failure_adjustment = "Reduce delivery breadth and retest willingness-to-pay before scaling the offer."
        else:
            failure_adjustment = "Re-open assumption review and run one narrower evidence loop before advancing."
        if external_actor_assessment is not None and competition_pressure >= 5.5:
            failure_adjustment += " Assume competitive response speed is part of the downside path."

        return [
            ConditionalBranchOutcome(
                branch_kind="early_signal",
                trigger=self.early_signal_trigger(step, clarity, signal_reached),
                projected_progress=round(min(10.0, progress + early_progress_bonus), 4),
                projected_learning=round(min(10.0, learning + early_learning_bonus), 4),
                projected_risk=round(max(0.0, risk - early_risk_reduction), 4),
                projected_decision_debt=round(max(0.0, decision_debt - early_debt_reduction), 4),
                projected_confidence=round(min(0.95, confidence + early_confidence_bonus), 4),
                recommended_adjustment=early_adjustment,
            ),
            ConditionalBranchOutcome(
                branch_kind="assumption_failure",
                trigger=(
                    f"If '{weakest_assumption.statement}' weakens during this phase, "
                    "the path should branch into assumption repair rather than continued expansion."
                ),
                projected_progress=round(max(0.0, progress - failure_progress_penalty), 4),
                projected_learning=round(min(10.0, learning + failure_learning_bonus), 4),
                projected_risk=round(min(10.0, risk + failure_risk_penalty), 4),
                projected_decision_debt=round(min(10.0, decision_debt + failure_debt_penalty), 4),
                projected_confidence=round(max(0.05, confidence - failure_confidence_penalty), 4),
                recommended_adjustment=failure_adjustment,
            ),
        ]

    def weakest_assumption(self, assumptions: list[Assumption]) -> Assumption:
        return min(
            assumptions,
            key=lambda assumption: (
                0 if assumption.sensitivity == "high" else 1,
                assumption.confidence,
                assumption.assumption_id,
            ),
        )

    def early_signal_trigger(self, step: ScenarioProgressStep, clarity: float, signal_reached: bool) -> str:
        if signal_reached:
            return "If this phase reaches a stronger-than-expected internal signal, narrow the path and validate externally."
        if clarity >= 6.0:
            return (
                f"If '{step.label}' produces buyer evidence earlier than the expected {step.timing_range.expected}"
                f" {step.timing_range.unit}, treat it as an early-signal branch."
            )
        return (
            f"If '{step.label}' resolves uncertainty materially faster than the expected {step.timing_range.expected}"
            f" {step.timing_range.unit}, branch into focused validation."
        )
