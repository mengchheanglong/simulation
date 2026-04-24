"""Deterministic copied-state external actor assessment for bounded v2 preview."""

from __future__ import annotations

from .actor_society import ActorSocietyModel
from .actor_relationship_graph import ActorRelationshipGraphModel
from ..contracts import (
    ActorResponseProjection,
    ExternalActorAssessment,
    ExternalActorProjection,
    SimulationPacket,
    ScenarioPacket,
)
from ..scoring.config import ExternalActorModelConfig


class ExternalActorModel:
    """Build a bounded external-actor assessment from copied kernel snapshot state."""

    def __init__(self, config: ExternalActorModelConfig):
        self.config = config
        self.actor_society_model = ActorSocietyModel(config)
        self.relationship_graph_model = ActorRelationshipGraphModel()

    def assess(self, packet: SimulationPacket, scenario: ScenarioPacket) -> ExternalActorAssessment:
        actors = self.select_primary_actors(packet, scenario)
        text = " ".join([scenario.name, scenario.hypothesis, *scenario.plan_outline]).lower()

        competition_pressure = 0.0
        adoption_friction = 0.0
        ecosystem_support = 0.0
        actor_responses: list[ActorResponseProjection] = []
        notes: list[str] = []

        for actor in actors:
            influence = self.level_value(actor.influence_level)
            responsiveness = self.level_value(actor.responsiveness)
            response = self.response_projection(actor, text)
            actor_responses.append(response)

            if actor.stance == "competitive":
                competition_pressure += (
                    influence * self.config.competitive_pressure_weights["influence"]
                ) + (
                    responsiveness * self.config.competitive_pressure_weights["responsiveness"]
                )
                notes.append(f"{actor.actor_label} can intensify competitive pressure on this path.")
            elif actor.stance == "constraining":
                adoption_friction += (
                    influence * self.config.constraining_friction_weights["influence"]
                ) + (
                    responsiveness * self.config.constraining_friction_weights["responsiveness"]
                )
                notes.append(f"{actor.actor_label} can slow adoption or approval timing.")
            elif actor.stance == "supportive":
                ecosystem_support += (
                    influence * self.config.supportive_ecosystem_weights["influence"]
                ) + (
                    responsiveness * self.config.supportive_ecosystem_weights["responsiveness"]
                )
                notes.append(f"{actor.actor_label} can improve distribution or trust on this path.")
            else:
                adoption_friction += (
                    influence * self.config.neutral_friction_influence_multiplier
                )

            if actor.actor_type == "regulator":
                adoption_friction += self.config.actor_type_friction_bonus.get("regulator", 0.0)
            elif actor.actor_type == "platform":
                competition_pressure += self.config.actor_type_pressure_bonus.get("platform", 0.0)
            elif actor.actor_type == "partner":
                ecosystem_support += self.config.actor_type_support_bonus.get("partner", 0.0)

            if response.effect_direction == "pressure":
                competition_pressure += response.response_intensity * self.config.response_effect_aggregate_multiplier
            elif response.effect_direction == "constraint":
                adoption_friction += response.response_intensity * self.config.response_effect_aggregate_multiplier
            elif response.effect_direction == "support":
                ecosystem_support += response.response_intensity * self.config.response_effect_aggregate_multiplier

        if "service" in text or "offer" in text:
            adoption_friction += self.config.scenario_text_pressure_bonus["service_or_offer_adoption_friction"]
        if "tool" in text or "platform" in text or "automation" in text:
            competition_pressure += self.config.scenario_text_pressure_bonus["tool_like_competition_pressure"]
        if "research" in text or "interview" in text or "pilot" in text:
            ecosystem_support += self.config.scenario_text_pressure_bonus["research_like_ecosystem_support"]

        interaction_cycles, ecosystem_volatility = self.actor_society_model.build_cycles(actors, actor_responses)
        relationship_graph = self.relationship_graph_model.build_assessment(
            actors,
            actor_responses,
            packet.kernel_snapshot.external_actor_relationships,
        )
        if interaction_cycles:
            competition_pressure += sum(cycle.competition_shift for cycle in interaction_cycles)
            adoption_friction += sum(cycle.adoption_shift for cycle in interaction_cycles)
            ecosystem_support += sum(cycle.support_shift for cycle in interaction_cycles)
            notes.append("Bounded actor-society interaction cycles were projected from copied-state actors.")

        competition_pressure = round(min(10.0, competition_pressure), 4)
        adoption_friction = round(min(10.0, adoption_friction), 4)
        ecosystem_support = round(min(10.0, ecosystem_support), 4)
        ecosystem_volatility = round(min(10.0, ecosystem_volatility), 4)

        if not notes:
            notes.append("No strong copied-state external actor pressure was selected for this scenario.")

        return ExternalActorAssessment(
            primary_actors=[actor.actor_id for actor in actors],
            competition_pressure=competition_pressure,
            adoption_friction=adoption_friction,
            ecosystem_support=ecosystem_support,
            ecosystem_volatility=ecosystem_volatility,
            actor_responses=actor_responses,
            relationship_graph=relationship_graph,
            interaction_cycles=interaction_cycles,
            assessment_notes=notes[:4],
        )

    def select_primary_actors(
        self,
        packet: SimulationPacket,
        scenario: ScenarioPacket,
    ) -> list[ExternalActorProjection]:
        actors = list(packet.kernel_snapshot.external_actor_projections)
        if not actors:
            return []

        text = " ".join([scenario.name, scenario.hypothesis, *scenario.plan_outline]).lower()
        ranked = sorted(
            actors,
            key=lambda actor: (
                -self.actor_relevance(actor, text),
                -self.level_value(actor.influence_level),
                -self.level_value(actor.responsiveness),
                actor.actor_id,
            ),
        )
        return ranked[: self.config.actor_selection_limit]

    def actor_relevance(self, actor: ExternalActorProjection, text: str) -> float:
        score = 0.0
        actor_keywords = self.config.actor_type_keywords.get(actor.actor_type, ())
        if any(word in text for word in actor_keywords):
            score += self.config.actor_type_relevance_bias.get(actor.actor_type, 0.0)
        score += self.config.stance_relevance_bias.get(actor.stance, 0.0)
        return score

    def level_value(self, level: str) -> float:
        return self.config.level_rank.get(level, self.config.level_rank.get("medium", 2.0))

    def response_projection(self, actor: ExternalActorProjection, text: str) -> ActorResponseProjection:
        influence = self.level_value(actor.influence_level)
        responsiveness = self.level_value(actor.responsiveness)
        base_intensity = (
            influence * self.config.response_intensity_influence_weight
        ) + (
            responsiveness * self.config.response_intensity_responsiveness_weight
        )

        if actor.actor_type == "competitor":
            if any(word in text for word in {"tool", "automation", "platform", "prototype"}):
                return ActorResponseProjection(
                    actor_id=actor.actor_id,
                    actor_label=actor.actor_label,
                    response_kind="accelerate_competition",
                    effect_direction="pressure",
                    response_timing="immediate" if actor.responsiveness == "high" else "near_term",
                    response_intensity=self.response_intensity("accelerate_competition", base_intensity),
                    rationale="Competitors are more likely to accelerate when product-like motion becomes visible.",
                )
            return ActorResponseProjection(
                actor_id=actor.actor_id,
                actor_label=actor.actor_label,
                response_kind="copy_positioning",
                effect_direction="pressure",
                response_timing="near_term",
                response_intensity=self.response_intensity("copy_positioning", base_intensity),
                rationale="Competitors can echo positioning once the path becomes legible.",
            )
        if actor.actor_type == "buyer_group":
            return ActorResponseProjection(
                actor_id=actor.actor_id,
                actor_label=actor.actor_label,
                response_kind="demand_proof",
                effect_direction="constraint" if actor.stance != "supportive" else "support",
                response_timing="immediate" if "service" in text or "offer" in text else "near_term",
                response_intensity=self.response_intensity("demand_proof", base_intensity),
                rationale="Buyer groups tend to demand stronger proof before sustained adoption.",
            )
        if actor.actor_type == "partner":
            return ActorResponseProjection(
                actor_id=actor.actor_id,
                actor_label=actor.actor_label,
                response_kind="open_distribution",
                effect_direction="support" if actor.stance == "supportive" else "neutral",
                response_timing="near_term",
                response_intensity=self.response_intensity("open_distribution", base_intensity),
                rationale="Partners can amplify distribution once the path produces a credible signal.",
            )
        if actor.actor_type == "regulator":
            return ActorResponseProjection(
                actor_id=actor.actor_id,
                actor_label=actor.actor_label,
                response_kind="demand_proof",
                effect_direction="constraint",
                response_timing="near_term",
                response_intensity=self.response_intensity("demand_proof", base_intensity),
                rationale="Regulators increase proof and approval requirements when workflows look durable.",
            )
        return ActorResponseProjection(
            actor_id=actor.actor_id,
            actor_label=actor.actor_label,
            response_kind="watch_and_wait",
            effect_direction="neutral",
            response_timing="delayed",
            response_intensity=self.response_intensity("watch_and_wait", base_intensity),
            rationale="This actor is more likely to observe the path than to react immediately.",
        )

    def response_intensity(self, response_kind: str, base_intensity: float) -> float:
        return min(
            10.0,
            max(
                1.0,
                round(base_intensity + self.config.response_kind_intensity_offsets.get(response_kind, 0.0), 4),
            ),
        )
