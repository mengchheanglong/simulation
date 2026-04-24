"""Deterministic copied-state environment assessment for Simulation Layer v1."""

from __future__ import annotations

from ..contracts import EnvironmentAssessment, EnvironmentFactor, KernelSnapshotPacket, ScenarioPacket, SimulationPacket
from ..scoring.config import BranchScoringConfig


class EnvironmentModel:
    """Estimate bounded external pressure and delay risk from copied environment factors."""

    def __init__(self, config: BranchScoringConfig):
        self.config = config

    def assess(self, packet: SimulationPacket, scenario: ScenarioPacket) -> EnvironmentAssessment:
        factors = self.primary_factors(packet.kernel_snapshot, scenario)
        text = " ".join([scenario.name, scenario.hypothesis, *scenario.plan_outline]).lower()
        external_pressure_score = self.external_pressure_score(factors)
        delay_risk_score = self.delay_risk_score(factors, text)
        market_signal_clarity = self.market_signal_clarity(factors, text)
        uncertainty_penalty = self.uncertainty_penalty(factors, text)
        assessment_notes = self.assessment_notes(factors, external_pressure_score, delay_risk_score, market_signal_clarity)
        assessment = EnvironmentAssessment(
            primary_factors=[factor.factor_id for factor in factors],
            external_pressure_score=round(external_pressure_score, 4),
            delay_risk_score=round(delay_risk_score, 4),
            market_signal_clarity=round(market_signal_clarity, 4),
            uncertainty_penalty=round(uncertainty_penalty, 4),
            assessment_notes=assessment_notes,
        )
        assessment.validate()
        return assessment

    def primary_factors(self, snapshot: KernelSnapshotPacket, scenario: ScenarioPacket) -> list[EnvironmentFactor]:
        if snapshot.environment_factors:
            if scenario.environment_focus:
                focused = [factor for factor in snapshot.environment_factors if factor.factor_id in scenario.environment_focus]
                if focused:
                    return focused
            return list(snapshot.environment_factors)
        return []

    def external_pressure_score(self, factors: list[EnvironmentFactor]) -> float:
        if not factors:
            return 3.5
        total = 0.0
        for factor in factors:
            impact = self.config.environment_model.impact_rank.get(factor.impact_level, 2.0)
            bias = self.config.environment_model.category_pressure_bias.get(factor.category.lower(), 1.0)
            total += impact * bias
        return min(10.0, 2.0 + total / max(1, len(factors)))

    def delay_risk_score(self, factors: list[EnvironmentFactor], text: str) -> float:
        score = 2.5
        score += self.keyword_hits(text, self.config.environment_model.delay_keywords) * 0.9
        for factor in factors:
            if factor.category.lower() in {"timing", "resource"}:
                score += self.config.environment_model.impact_rank.get(factor.impact_level, 2.0) * 0.55
        return min(10.0, score)

    def market_signal_clarity(self, factors: list[EnvironmentFactor], text: str) -> float:
        score = 5.0 + self.keyword_hits(text, self.config.environment_model.market_keywords) * 0.55
        for factor in factors:
            if factor.category.lower() == "market":
                if "clear" in factor.state.lower() or "active" in factor.state.lower():
                    score += 0.7
                if "noisy" in factor.state.lower() or "weak" in factor.state.lower():
                    score -= 0.8
        return max(0.0, min(10.0, score))

    def uncertainty_penalty(self, factors: list[EnvironmentFactor], text: str) -> float:
        penalty = self.keyword_hits(text, self.config.environment_model.uncertainty_keywords) * 0.35
        for factor in factors:
            penalty += (1.0 - factor.confidence) * self.config.environment_model.impact_rank.get(factor.impact_level, 2.0)
        return min(10.0, penalty)

    def assessment_notes(
        self,
        factors: list[EnvironmentFactor],
        external_pressure_score: float,
        delay_risk_score: float,
        market_signal_clarity: float,
    ) -> list[str]:
        notes: list[str] = []
        if any(factor.category.lower() == "market" for factor in factors):
            notes.append("Market-facing conditions materially affect this scenario.")
        if any(factor.category.lower() == "timing" for factor in factors):
            notes.append("Time-delay conditions can shift when evidence arrives.")
        if delay_risk_score >= 6.0:
            notes.append("Delay risk is materially elevated in the copied environment projection.")
        if external_pressure_score >= 5.5:
            notes.append("External pressure is high enough to shape scenario throughput and risk.")
        if market_signal_clarity < 5.0:
            notes.append("Signal clarity is weak, so real-world evidence may be harder to interpret.")
        return notes or ["Environment conditions remain bounded in the current copied-state projection."]

    def keyword_hits(self, text: str, keywords: frozenset[str]) -> int:
        return sum(1 for keyword in keywords if keyword in text)
