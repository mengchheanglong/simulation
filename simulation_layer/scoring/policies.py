"""Inspectable scoring policy helpers for Simulation Layer v0."""

from __future__ import annotations

from dataclasses import replace

from ..contracts import (
    Criterion,
    CriterionScore,
    EnvironmentAssessment,
    ExternalActorAssessment,
    RiskMap,
    RoleInteractionAssessment,
    ScenarioPacket,
    ScenarioProgressStep,
    ScenarioResult,
    SimulationPacket,
    UncertaintyRange,
    clamp_to_scale,
    confidence_average,
)
from ..modeling.environment_model import EnvironmentModel
from ..modeling.external_actor_model import ExternalActorModel
from ..modeling.role_model import RoleInteractionModel
from ..modeling.shadow_execution import ShadowExecutionModel
from .config import BranchScoringConfig


class BranchScoringPolicies:
    """Encapsulates inspectable scenario scoring and heuristic policy logic."""

    def __init__(self, config: BranchScoringConfig, *, enable_external_actor_preview: bool = False):
        self.config = config
        self.enable_external_actor_preview = enable_external_actor_preview
        self.environment_model = EnvironmentModel(config)
        self.external_actor_model = ExternalActorModel(config.external_actor_model)
        self.role_model = RoleInteractionModel(config)
        self.shadow_execution_model = ShadowExecutionModel()

    def evaluate_scenario(self, packet: SimulationPacket, scenario: ScenarioPacket) -> ScenarioResult:
        text = self.scenario_text(scenario)
        burdens = self.scenario_burdens(scenario)
        environment_assessment = self.environment_model.assess(packet, scenario)
        external_actor_assessment = self.external_actor_assess(packet, scenario)
        role_interaction = self.role_model.assess(packet, scenario, burdens)
        score_entries = [
            self.score_criterion(
                packet,
                scenario,
                criterion,
                text,
                burdens,
                role_interaction,
                environment_assessment,
                external_actor_assessment,
            )
            for criterion in packet.scoring_framework.criteria
        ]

        weighted_score = sum(entry.weighted_value for entry in score_entries)
        scenario_confidence = self.scenario_confidence(
            packet,
            scenario,
            role_interaction,
            environment_assessment,
            external_actor_assessment,
        )
        weighted_score_range = self.weighted_score_range(
            weighted_score,
            role_interaction,
            environment_assessment,
        )
        projected_signal_window = self.projected_signal_window(
            packet,
            scenario,
            role_interaction,
            environment_assessment,
        )
        progression_steps = self.progression_steps(
            scenario,
            role_interaction,
            environment_assessment,
            projected_signal_window,
        )
        shadow_execution_trace = self.shadow_execution_model.build_trace(
            scenario,
            progression_steps,
            role_interaction,
            environment_assessment,
            external_actor_assessment,
            initial_confidence=scenario_confidence,
        )
        top_scores = sorted(score_entries, key=lambda entry: entry.value, reverse=True)
        low_scores = sorted(score_entries, key=lambda entry: entry.value)

        return ScenarioResult(
            scenario_id=scenario.scenario_id,
            assumptions=[replace(assumption) for assumption in scenario.assumptions],
            scores=score_entries,
            weighted_score=round(weighted_score, 4),
            scenario_confidence=round(scenario_confidence, 4),
            upside=[self.criterion_upside(entry) for entry in top_scores[:2]],
            downside=[self.criterion_downside(entry) for entry in low_scores[:2]],
            bottlenecks=self.build_bottlenecks(packet, burdens),
            fragile_points=self.fragile_points(scenario, role_interaction, external_actor_assessment),
            hidden_dependencies=self.hidden_dependencies(packet, scenario, burdens),
            second_order_effects=self.second_order_effects(text, environment_assessment, external_actor_assessment),
            risk_map=self.risk_map(packet, scenario, burdens, role_interaction, external_actor_assessment),
            role_interaction=role_interaction,
            environment_assessment=environment_assessment,
            weighted_score_range=weighted_score_range,
            projected_signal_window=projected_signal_window,
            progression_steps=progression_steps,
            shadow_execution_trace=shadow_execution_trace,
            external_actor_assessment=external_actor_assessment,
        )

    def external_actor_assess(
        self,
        packet: SimulationPacket,
        scenario: ScenarioPacket,
    ) -> ExternalActorAssessment | None:
        if not self.enable_external_actor_preview:
            return None
        if not packet.kernel_snapshot.external_actor_projections:
            return None
        return self.external_actor_model.assess(packet, scenario)

    def score_criterion(
        self,
        packet: SimulationPacket,
        scenario: ScenarioPacket,
        criterion: Criterion,
        text: str,
        burdens: dict[str, float],
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
        external_actor_assessment: ExternalActorAssessment | None,
    ) -> CriterionScore:
        scale = packet.scoring_framework.score_scale
        base_confidence = confidence_average(scenario.assumptions) * self.config.weights.base_confidence_multiplier
        speed_score = self.time_to_signal_score(text, burdens)
        learning_score = self.learning_value_score(text, scenario)
        leverage_score = self.long_term_leverage_score(text, burdens)
        reversibility_score = self.reversibility_score(text, burdens)
        operator_load_score = self.operator_load_score(packet, burdens, role_interaction)
        risk_exposure_score = self.risk_exposure_score(scenario, burdens, role_interaction)
        actor_response_pressure = self.actor_response_pressure(external_actor_assessment)
        actor_response_support = self.actor_response_support(external_actor_assessment)

        criterion_id = criterion.criterion_id
        if criterion_id == "progress":
            value = (
                (base_confidence * self.config.weights.progress_base_confidence)
                + (learning_score * self.config.weights.progress_learning)
                + (speed_score * self.config.weights.progress_speed)
                + (leverage_score * self.config.weights.progress_leverage)
                + (risk_exposure_score * self.config.weights.progress_risk_exposure)
                - (role_interaction.throughput_pressure * self.config.weights.progress_role_throughput_penalty)
                - (environment_assessment.external_pressure_score * 0.08)
                + (environment_assessment.market_signal_clarity * 0.08)
                - ((external_actor_assessment.competition_pressure * 0.05) if external_actor_assessment else 0.0)
                - ((external_actor_assessment.adoption_friction * 0.05) if external_actor_assessment else 0.0)
                + ((external_actor_assessment.ecosystem_support * 0.04) if external_actor_assessment else 0.0)
                - ((external_actor_assessment.ecosystem_volatility * 0.03) if external_actor_assessment else 0.0)
                - (actor_response_pressure * 0.03)
                + (actor_response_support * 0.02)
            )
            rationale = "Progress combines assumption strength, learning speed, leverage, downside control, role throughput drag, and environment pressure."
        elif criterion_id == "time_to_signal":
            value = speed_score - (
                role_interaction.coordination_cost * self.config.weights.time_to_signal_role_coordination_penalty
            ) - (environment_assessment.delay_risk_score * 0.11) - (
                (external_actor_assessment.adoption_friction * 0.06) if external_actor_assessment else 0.0
            ) - (
                (external_actor_assessment.ecosystem_volatility * 0.03) if external_actor_assessment else 0.0
            ) - (actor_response_pressure * 0.025)
            rationale = "Time-to-signal is estimated from plan words plus copied-state coordination friction and delay pressure."
        elif criterion_id == "learning_value":
            value = learning_score + (actor_response_pressure * 0.04)
            rationale = "Learning value increases when the scenario is rich in interview, experiment, and validation moves."
        elif criterion_id == "reversibility":
            value = reversibility_score - (actor_response_pressure * 0.02)
            rationale = "Reversibility rewards narrow, pilot-like plans and penalizes lock-in heavy moves."
        elif criterion_id == "operator_load":
            value = operator_load_score - (actor_response_pressure * 0.03)
            rationale = "Operator-load score is the inverse of expected attention and coordination burden."
        elif criterion_id == "risk_exposure":
            value = risk_exposure_score - (environment_assessment.external_pressure_score * 0.12) - (
                ((external_actor_assessment.competition_pressure + external_actor_assessment.adoption_friction) * 0.08)
                if external_actor_assessment
                else 0.0
            ) + (
                (external_actor_assessment.ecosystem_support * 0.04) if external_actor_assessment else 0.0
            ) - (
                (external_actor_assessment.ecosystem_volatility * 0.04) if external_actor_assessment else 0.0
            ) - (actor_response_pressure * 0.05) + (actor_response_support * 0.02)
            rationale = "Risk exposure is derived from burden, assumption fragility, lock-in indicators, and external pressure."
        elif criterion_id == "long_term_leverage":
            value = leverage_score + (actor_response_support * 0.03) - (actor_response_pressure * 0.02)
            rationale = "Long-term leverage rises when the scenario creates repeatable or scalable assets."
        else:
            value = base_confidence
            rationale = "Unknown criteria fall back to assumption-confidence scoring in v0."

        value = clamp_to_scale(value, scale)
        return CriterionScore(
            criterion_id=criterion.criterion_id,
            criterion_label=criterion.label,
            value=round(value, 4),
            weighted_value=round(value * criterion.weight, 4),
            rationale=rationale,
        )

    def scenario_text(self, scenario: ScenarioPacket) -> str:
        return " ".join([scenario.name, scenario.hypothesis, *scenario.plan_outline]).lower()

    def scenario_burdens(self, scenario: ScenarioPacket) -> dict[str, float]:
        profile = scenario.resource_profile
        return {
            "operator": self.burden_from_profile(profile.get("operator_load")),
            "cash": self.burden_from_profile(profile.get("cash_requirement")),
            "coordination": self.burden_from_profile(profile.get("coordination_complexity")),
        }

    def burden_from_profile(self, value: object) -> float:
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in self.config.burdens.resource_burden:
                return self.config.burdens.resource_burden[normalized]
        return self.config.burdens.default_burden

    def keyword_hits(self, text: str, words: frozenset[str]) -> int:
        return sum(1 for word in words if word in text)

    def time_to_signal_score(self, text: str, burdens: dict[str, float]) -> float:
        score = self.config.bases.time_to_signal
        score += self.keyword_hits(text, self.config.keywords.fast_signal) * self.config.weights.time_to_signal_fast_bonus
        score -= self.keyword_hits(text, self.config.keywords.slow_signal) * self.config.weights.time_to_signal_slow_penalty
        score -= (burdens["coordination"] - self.config.burdens.default_burden) * self.config.weights.time_to_signal_coordination_penalty
        return score

    def learning_value_score(self, text: str, scenario: ScenarioPacket) -> float:
        score = self.config.bases.learning_value + self.keyword_hits(text, self.config.keywords.learning) * 1.0
        high_sensitivity = sum(1 for assumption in scenario.assumptions if assumption.sensitivity == "high")
        score += high_sensitivity * self.config.weights.learning_high_sensitivity_bonus
        return score

    def long_term_leverage_score(self, text: str, burdens: dict[str, float]) -> float:
        score = self.config.bases.long_term_leverage + self.keyword_hits(text, self.config.keywords.leverage) * 1.1
        score -= max(0.0, burdens["cash"] - self.config.burdens.default_burden) * self.config.weights.leverage_cash_penalty
        return score

    def reversibility_score(self, text: str, burdens: dict[str, float]) -> float:
        score = self.config.bases.reversibility
        score += self.keyword_hits(text, self.config.keywords.reversible) * 0.9
        score -= self.keyword_hits(text, self.config.keywords.lock_in) * 0.8
        score -= max(0.0, burdens["cash"] - self.config.burdens.default_burden) * self.config.weights.reversibility_cash_penalty
        return score

    def operator_load_score(
        self,
        packet: SimulationPacket,
        burdens: dict[str, float],
        role_interaction: RoleInteractionAssessment,
    ) -> float:
        review_penalty = self.config.review_pressure.operator_load_penalty.get(
            packet.kernel_snapshot.review_pressure.strip().lower(),
            self.config.review_pressure.default_operator_load_penalty,
        )
        burden = (
            burdens["operator"]
            + (burdens["coordination"] * self.config.weights.operator_coordination_multiplier)
            + review_penalty
            + (
                len(role_interaction.constrained_roles)
                * self.config.weights.operator_load_role_review_penalty
            )
        )
        return 10.0 - burden

    def risk_exposure_score(
        self,
        scenario: ScenarioPacket,
        burdens: dict[str, float],
        role_interaction: RoleInteractionAssessment,
    ) -> float:
        avg_conf = confidence_average(scenario.assumptions)
        fragile_penalty = 0.0
        for assumption in scenario.assumptions:
            if assumption.sensitivity == "high":
                fragile_penalty += (1.0 - assumption.confidence) * self.config.weights.risk_high_sensitivity_penalty
            elif assumption.sensitivity == "medium":
                fragile_penalty += (1.0 - assumption.confidence) * self.config.weights.risk_medium_sensitivity_penalty
            else:
                fragile_penalty += (1.0 - assumption.confidence) * self.config.weights.risk_low_sensitivity_penalty
        burden = (burdens["operator"] + burdens["cash"] + burdens["coordination"]) / 3.0
        score = (avg_conf * 8.0) - fragile_penalty - (
            (burden - self.config.burdens.default_burden) * self.config.weights.risk_burden_penalty
        ) - (len(role_interaction.constrained_roles) * self.config.weights.risk_role_constraint_penalty)
        return score

    def scenario_confidence(
        self,
        packet: SimulationPacket,
        scenario: ScenarioPacket,
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
        external_actor_assessment: ExternalActorAssessment | None,
    ) -> float:
        shared_confidence = confidence_average(packet.shared_assumptions) if packet.shared_assumptions else 0.6
        scenario_confidence = confidence_average(scenario.assumptions)
        review_penalty = self.config.review_pressure.scenario_confidence_penalty.get(
            packet.kernel_snapshot.review_pressure.strip().lower(),
            self.config.review_pressure.default_scenario_confidence_penalty,
        )
        value = (
            (scenario_confidence * 0.7)
            + (shared_confidence * 0.3)
            - review_penalty
            - (len(role_interaction.constrained_roles) * self.config.weights.scenario_confidence_role_penalty)
            - (environment_assessment.uncertainty_penalty * 0.015)
            - ((external_actor_assessment.competition_pressure * 0.004) if external_actor_assessment else 0.0)
            - ((external_actor_assessment.adoption_friction * 0.004) if external_actor_assessment else 0.0)
            + ((external_actor_assessment.ecosystem_support * 0.002) if external_actor_assessment else 0.0)
            - ((external_actor_assessment.ecosystem_volatility * 0.003) if external_actor_assessment else 0.0)
            - (self.actor_response_pressure(external_actor_assessment) * 0.0025)
            + (self.actor_response_support(external_actor_assessment) * 0.0015)
        )
        return max(self.config.thresholds.scenario_confidence_floor, min(self.config.thresholds.scenario_confidence_ceiling, value))

    def criterion_upside(self, score: CriterionScore) -> str:
        return f"{score.criterion_label} looks strong because the scenario scores {score.value:.1f}/10 on this criterion."

    def criterion_downside(self, score: CriterionScore) -> str:
        return f"{score.criterion_label} is exposed because the scenario scores only {score.value:.1f}/10 on this criterion."

    def weighted_score_range(
        self,
        weighted_score: float,
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
    ) -> UncertaintyRange:
        spread = (
            0.45
            + (len(role_interaction.constrained_roles) * 0.18)
            + (environment_assessment.uncertainty_penalty * 0.06)
            + (environment_assessment.delay_risk_score * 0.03)
        )
        low = max(0.0, weighted_score - spread)
        high = min(10.0, weighted_score + spread)
        if spread < 0.8:
            label = "tight"
        elif spread < 1.4:
            label = "moderate"
        else:
            label = "wide"
        return UncertaintyRange(
            low=round(low, 4),
            expected=round(weighted_score, 4),
            high=round(high, 4),
            unit="weighted_score",
            label=label,
            notes=[
                "Range widens when copied-state constraints and uncertainty penalties are higher.",
                "This is a deterministic uncertainty band, not a probabilistic forecast.",
            ],
        )

    def projected_signal_window(
        self,
        packet: SimulationPacket,
        scenario: ScenarioPacket,
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
    ) -> UncertaintyRange:
        horizon_days = self.time_horizon_days(packet.goal.time_horizon)
        base_days = max(5.0, len(scenario.plan_outline) * 7.0)
        expected = base_days + role_interaction.coordination_cost + environment_assessment.delay_risk_score
        expected = min(float(horizon_days), expected)
        low = max(1.0, expected * 0.65)
        high = min(float(horizon_days), expected * 1.35)
        if expected <= 21:
            label = "fast"
        elif expected <= 45:
            label = "moderate"
        else:
            label = "slow"
        return UncertaintyRange(
            low=round(low, 2),
            expected=round(expected, 2),
            high=round(high, 2),
            unit="days",
            label=label,
            notes=[
                "Signal timing reflects plan length plus copied-state coordination and delay pressure.",
                "High-end timing assumes slower evidence loops under friction.",
            ],
        )

    def progression_steps(
        self,
        scenario: ScenarioPacket,
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
        projected_signal_window: UncertaintyRange,
    ) -> list[ScenarioProgressStep]:
        total_expected_days = projected_signal_window.expected
        total_low_days = projected_signal_window.low
        total_high_days = projected_signal_window.high
        step_count = max(1, len(scenario.plan_outline))
        steps: list[ScenarioProgressStep] = []
        for index, label in enumerate(scenario.plan_outline, start=1):
            fraction = index / step_count
            timing = UncertaintyRange(
                low=round(max(1.0, total_low_days * fraction), 2),
                expected=round(max(1.0, total_expected_days * fraction), 2),
                high=round(max(1.0, total_high_days * fraction), 2),
                unit="days",
                label="projected_step_window",
                notes=[
                    "Step timing is cumulative and deterministic from the scenario progression model.",
                ],
            )
            steps.append(
                ScenarioProgressStep(
                    step_id=f"{scenario.scenario_id}.step_{index}",
                    label=label,
                    phase_index=index,
                    timing_range=timing,
                    gating_factor=self.step_gating_factor(label, role_interaction, environment_assessment),
                    uncertainty_note=self.step_uncertainty_note(label, role_interaction, environment_assessment),
                )
            )
        return steps

    def step_gating_factor(
        self,
        label: str,
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
    ) -> str:
        text = label.lower()
        if any(word in text for word in {"interview", "buyer", "offer", "research"}):
            return "market feedback quality"
        if any(word in text for word in {"build", "prototype", "tool", "automation"}):
            return "build throughput under review and delay pressure"
        if role_interaction.constrained_roles:
            return "constrained role throughput"
        if environment_assessment.delay_risk_score >= 6.0:
            return "external delay pressure"
        return "normal bounded execution pacing"

    def step_uncertainty_note(
        self,
        label: str,
        role_interaction: RoleInteractionAssessment,
        environment_assessment: EnvironmentAssessment,
    ) -> str:
        text = label.lower()
        if any(word in text for word in {"validate", "test", "pilot"}):
            return "Evidence quality at this step can shift the later ranking materially."
        if environment_assessment.market_signal_clarity < 5.0:
            return "Signal interpretation is noisy under the current environment projection."
        if role_interaction.review_bottleneck:
            return role_interaction.review_bottleneck
        return "Uncertainty is bounded but still sensitive to early step execution quality."

    def time_horizon_days(self, value: str) -> int:
        normalized = value.strip().lower()
        digits = "".join(char for char in normalized if char.isdigit())
        amount = int(digits) if digits else 30
        if normalized.endswith("d"):
            return amount
        if normalized.endswith("w"):
            return amount * 7
        if normalized.endswith("m"):
            return amount * 30
        return amount

    def build_bottlenecks(self, packet: SimulationPacket, burdens: dict[str, float]) -> list[str]:
        bottlenecks = list(packet.kernel_snapshot.current_bottlenecks[:2])
        if burdens["operator"] >= self.config.thresholds.high_burden_threshold:
            bottlenecks.append("Operator attention is a likely gating bottleneck.")
        if burdens["coordination"] >= self.config.thresholds.high_burden_threshold:
            bottlenecks.append("Coordination overhead may slow decision-to-action loops.")
        if burdens["cash"] >= self.config.thresholds.high_burden_threshold:
            bottlenecks.append("Cash requirement may constrain how long the scenario can run before a signal arrives.")
        return bottlenecks or ["No dominant bottleneck identified in v0 heuristics."]

    def fragile_points(
        self,
        scenario: ScenarioPacket,
        role_interaction: RoleInteractionAssessment,
        external_actor_assessment: ExternalActorAssessment | None,
    ) -> list[str]:
        points = [
            f"Assumption '{assumption.statement}' is fragile due to {assumption.sensitivity} sensitivity."
            for assumption in scenario.assumptions
            if assumption.sensitivity == "high"
        ]
        if role_interaction.constrained_roles:
            points.append(
                "Role throughput is fragile because constrained copied-state roles could slow the scenario."
            )
        if external_actor_assessment and external_actor_assessment.competition_pressure >= 6.0:
            points.append("External copied-state competitive pressure is high enough to make the path more fragile.")
        if external_actor_assessment and external_actor_assessment.adoption_friction >= 6.0:
            points.append("External copied-state adoption friction could materially slow the path.")
        if external_actor_assessment and external_actor_assessment.ecosystem_volatility >= 6.0:
            points.append("Copied-state actor-society volatility is high enough to make downstream behavior less stable.")
        if external_actor_assessment:
            aggressive_responses = [
                response.actor_label
                for response in external_actor_assessment.actor_responses
                if response.effect_direction in {"pressure", "constraint"}
                and response.response_timing in {"immediate", "near_term"}
            ]
            if aggressive_responses:
                points.append(
                    "Bounded actor responses could intensify fragility: "
                    + ", ".join(sorted(aggressive_responses))
                    + "."
                )
        return points or ["The scenario has no high-sensitivity assumptions flagged in the input."]

    def hidden_dependencies(
        self, packet: SimulationPacket, scenario: ScenarioPacket, burdens: dict[str, float]
    ) -> list[str]:
        dependencies = []
        if burdens["operator"] >= self.config.thresholds.dependency_threshold:
            dependencies.append("This scenario depends on sustained operator review bandwidth.")
        if burdens["coordination"] >= self.config.thresholds.dependency_threshold:
            dependencies.append("This scenario depends on smooth role handoffs inside the kernel projection.")
        for assumption in scenario.assumptions:
            if assumption.source_type == "operator_judgment":
                dependencies.append(
                    f"The scenario depends on operator judgment remaining accurate for assumption '{assumption.assumption_id}'."
                )
        return dependencies or ["No dominant hidden dependency surfaced by the heuristic pass."]

    def second_order_effects(
        self,
        text: str,
        environment_assessment: EnvironmentAssessment,
        external_actor_assessment: ExternalActorAssessment | None,
    ) -> list[str]:
        effects = []
        if "service" in text:
            effects.append("Early service work may sharpen future product scope through direct demand feedback.")
        if "tool" in text or "automation" in text:
            effects.append("Tool-building may increase leverage later but can delay the first external signal.")
        if "research" in text or "interview" in text:
            effects.append("Research-heavy motion may improve decision quality while increasing option volume.")
        if environment_assessment.delay_risk_score >= 6.0:
            effects.append("Delay-heavy conditions may stretch the time between action and interpretable signal.")
        if external_actor_assessment and external_actor_assessment.ecosystem_support >= 5.5:
            effects.append("Supportive external actors could increase distribution leverage if the first signal is strong.")
        if external_actor_assessment and external_actor_assessment.competition_pressure >= 5.5:
            effects.append("Competitive external actors may compress the window for a differentiated move.")
        if external_actor_assessment and external_actor_assessment.ecosystem_volatility >= 5.5:
            effects.append("External actor interactions can amplify shifts across the wider ecosystem after early signal.")
        if external_actor_assessment:
            for response in external_actor_assessment.actor_responses[:2]:
                if response.effect_direction == "support":
                    effects.append(
                        f"{response.actor_label} may open distribution or trust if the path reaches signal quickly."
                    )
                elif response.effect_direction in {"pressure", "constraint"}:
                    effects.append(
                        f"{response.actor_label} may react via {response.response_kind}, which can shift the path after signal."
                    )
        return effects or ["Second-order effects remain modest or ambiguous under the current heuristic pass."]

    def risk_map(
        self,
        packet: SimulationPacket,
        scenario: ScenarioPacket,
        burdens: dict[str, float],
        role_interaction: RoleInteractionAssessment,
        external_actor_assessment: ExternalActorAssessment | None,
    ) -> RiskMap:
        breaks_first = []
        if burdens["operator"] >= max(burdens.values()):
            breaks_first.append("Operator throughput breaks first under sustained review pressure.")
        if burdens["coordination"] >= max(burdens.values()):
            breaks_first.append("Cross-role coordination breaks first if decisions stack up.")
        if burdens["cash"] >= max(burdens.values()):
            breaks_first.append("Budget runway breaks first if signal takes longer than expected.")
        if not breaks_first:
            breaks_first.append("Assumption confidence degrades before hard resource limits break.")

        uncertainties = [
            f"Uncertainty remains high around: {assumption.statement}"
            for assumption in scenario.assumptions
            if assumption.confidence < self.config.thresholds.low_assumption_confidence_threshold
        ] or ["No sub-0.65 assumption confidence was found in this scenario."]
        if external_actor_assessment and external_actor_assessment.primary_actors:
            uncertainties.append(
                f"External actor response remains uncertain around: {', '.join(external_actor_assessment.primary_actors)}"
            )
            near_term_responses = [
                response.actor_label
                for response in external_actor_assessment.actor_responses
                if response.response_timing in {"immediate", "near_term"}
                and response.effect_direction in {"pressure", "constraint"}
            ]
            if near_term_responses:
                uncertainties.append(
                    "Near-term actor response risk remains uncertain around: " + ", ".join(sorted(near_term_responses))
                )
            if external_actor_assessment.ecosystem_volatility >= 5.5:
                uncertainties.append("Actor-society interaction volatility could amplify ecosystem movement after early reactions.")

        if burdens["operator"] >= self.config.thresholds.dependency_threshold or packet.kernel_snapshot.review_pressure.strip().lower() == "high":
            operator_attention_dependencies = ["The scenario needs frequent operator review to stay on track."]
        else:
            operator_attention_dependencies = ["Operator attention demand appears bounded in the current plan shape."]
        if role_interaction.review_bottleneck not in operator_attention_dependencies:
            operator_attention_dependencies.append(role_interaction.review_bottleneck)

        text = self.scenario_text(scenario)
        if self.keyword_hits(text, self.config.keywords.lock_in) > 0:
            lock_in_risks = ["The plan contains platform/build choices that could reduce pivot speed."]
        else:
            lock_in_risks = ["Major lock-in signals are limited in the current scenario description."]
        if external_actor_assessment and external_actor_assessment.competition_pressure >= 6.0:
            lock_in_risks.append("Competitive external actors increase the cost of slow pivots.")
        if external_actor_assessment and external_actor_assessment.ecosystem_volatility >= 6.0:
            lock_in_risks.append("Volatile actor interaction loops can make delayed pivots more expensive.")

        if self.reversibility_score(text, burdens) < self.config.thresholds.reversibility_watch_threshold:
            reversibility_risks = ["Reversibility is weaker than the run average and should be watched."]
        else:
            reversibility_risks = ["The scenario remains reasonably reversible under early evidence."]

        return RiskMap(
            breaks_first=breaks_first,
            uncertainties=uncertainties,
            operator_attention_dependencies=operator_attention_dependencies,
            lock_in_risks=lock_in_risks,
            reversibility_risks=reversibility_risks,
        )

    def actor_response_pressure(self, external_actor_assessment: ExternalActorAssessment | None) -> float:
        if external_actor_assessment is None:
            return 0.0
        return sum(
            response.response_intensity
            for response in external_actor_assessment.actor_responses
            if response.effect_direction in {"pressure", "constraint"}
        ) / max(1, len(external_actor_assessment.actor_responses))

    def actor_response_support(self, external_actor_assessment: ExternalActorAssessment | None) -> float:
        if external_actor_assessment is None:
            return 0.0
        return sum(
            response.response_intensity
            for response in external_actor_assessment.actor_responses
            if response.effect_direction == "support"
        ) / max(1, len(external_actor_assessment.actor_responses))
