"""Deterministic bounded copied-state actor-society interactions."""

from __future__ import annotations

from ..contracts import (
    ActorInteractionEvent,
    ActorResponseProjection,
    ActorSocietyCycle,
    ExternalActorProjection,
)
from ..scoring.config import ExternalActorModelConfig


class ActorSocietyModel:
    """Project bounded external-actor interactions across a small number of cycles."""

    def __init__(self, config: ExternalActorModelConfig):
        self.config = config

    def build_cycles(
        self,
        actors: list[ExternalActorProjection],
        responses: list[ActorResponseProjection],
    ) -> tuple[list[ActorSocietyCycle], float]:
        if len(actors) < 2 or not responses:
            return [], 0.0

        actor_by_id = {actor.actor_id: actor for actor in actors}
        response_by_id = {response.actor_id: response for response in responses}
        actor_ids = sorted(response_by_id)

        cycles: list[ActorSocietyCycle] = []
        prior_volatility = 0.0
        for cycle_index in range(1, self.config.interaction_cycle_count + 1):
            events: list[ActorInteractionEvent] = []
            for source_index, source_id in enumerate(actor_ids):
                for target_id in actor_ids[source_index + 1 :]:
                    event = self.interaction_event(
                        actor_by_id[source_id],
                        actor_by_id[target_id],
                        response_by_id[source_id],
                        response_by_id[target_id],
                        cycle_index=cycle_index,
                        prior_volatility=prior_volatility,
                    )
                    events.append(event)

            if not events:
                break

            competition_shift = round(
                sum(event.intensity for event in events if event.effect_direction == "pressure")
                * self.config.interaction_effect_multipliers["pressure_to_competition"],
                4,
            )
            adoption_shift = round(
                sum(event.intensity for event in events if event.effect_direction == "constraint")
                * self.config.interaction_effect_multipliers["constraint_to_adoption"],
                4,
            )
            support_shift = round(
                sum(event.intensity for event in events if event.effect_direction == "support")
                * self.config.interaction_effect_multipliers["support_to_ecosystem"],
                4,
            )
            volatility = round(
                min(
                    10.0,
                    (
                        sum(event.intensity for event in events)
                        / max(1, len(events))
                        * self.config.interaction_volatility_multiplier
                    )
                    + prior_volatility * self.config.interaction_carryover_multiplier,
                ),
                4,
            )

            cycles.append(
                ActorSocietyCycle(
                    cycle_id=f"actor_society_cycle_{cycle_index}",
                    cycle_index=cycle_index,
                    active_actor_ids=list(actor_ids),
                    interaction_events=events,
                    competition_shift=competition_shift,
                    adoption_shift=adoption_shift,
                    support_shift=support_shift,
                    volatility=volatility,
                    notes=self.cycle_notes(events, volatility),
                )
            )
            prior_volatility = volatility

        ecosystem_volatility = round(
            sum(cycle.volatility for cycle in cycles) / max(1, len(cycles)),
            4,
        )
        return cycles, ecosystem_volatility

    def interaction_event(
        self,
        source_actor: ExternalActorProjection,
        target_actor: ExternalActorProjection,
        source_response: ActorResponseProjection,
        target_response: ActorResponseProjection,
        *,
        cycle_index: int,
        prior_volatility: float,
    ) -> ActorInteractionEvent:
        interaction_kind = self.interaction_kind(source_actor, target_actor, source_response, target_response)
        effect_direction = self.interaction_effect_direction(interaction_kind)
        base_intensity = (source_response.response_intensity + target_response.response_intensity) / 2.0
        intensity = min(
            10.0,
            round(
                base_intensity
                * self.config.interaction_kind_multipliers.get(interaction_kind, 1.0)
                + (prior_volatility * self.config.interaction_prior_volatility_weight)
                - ((cycle_index - 1) * self.config.interaction_cycle_decay),
                4,
            ),
        )
        intensity = max(1.0, intensity)

        return ActorInteractionEvent(
            source_actor_id=source_actor.actor_id,
            target_actor_id=target_actor.actor_id,
            interaction_kind=interaction_kind,
            effect_direction=effect_direction,
            intensity=intensity,
            rationale=self.interaction_rationale(interaction_kind, source_actor, target_actor),
        )

    def interaction_kind(
        self,
        source_actor: ExternalActorProjection,
        target_actor: ExternalActorProjection,
        source_response: ActorResponseProjection,
        target_response: ActorResponseProjection,
    ) -> str:
        actor_types = {source_actor.actor_type, target_actor.actor_type}
        if "competitor" in actor_types and (
            source_response.effect_direction in {"pressure", "constraint"}
            or target_response.effect_direction in {"pressure", "constraint"}
        ):
            return "competitive_countermove"
        if actor_types == {"partner", "buyer_group"} and (
            source_response.effect_direction == "support" or target_response.effect_direction == "support"
        ):
            return "partner_alignment"
        if "regulator" in actor_types or "buyer_group" in actor_types:
            return "proof_pressure"
        if source_response.effect_direction == "support" and target_response.effect_direction == "support":
            return "signal_amplification"
        return "watcher_follow_on"

    def interaction_effect_direction(self, interaction_kind: str) -> str:
        return {
            "competitive_countermove": "pressure",
            "partner_alignment": "support",
            "proof_pressure": "constraint",
            "signal_amplification": "support",
            "watcher_follow_on": "neutral",
        }[interaction_kind]

    def interaction_rationale(
        self,
        interaction_kind: str,
        source_actor: ExternalActorProjection,
        target_actor: ExternalActorProjection,
    ) -> str:
        if interaction_kind == "competitive_countermove":
            return (
                f"{source_actor.actor_label} and {target_actor.actor_label} create a tighter competitive loop "
                "once the path becomes legible."
            )
        if interaction_kind == "partner_alignment":
            return (
                f"{source_actor.actor_label} and {target_actor.actor_label} can reinforce a stronger adoption path "
                "when value is clearer."
            )
        if interaction_kind == "proof_pressure":
            return (
                f"{source_actor.actor_label} and {target_actor.actor_label} increase proof demands across the ecosystem."
            )
        if interaction_kind == "signal_amplification":
            return (
                f"{source_actor.actor_label} and {target_actor.actor_label} can amplify favorable signal spread."
            )
        return (
            f"{source_actor.actor_label} and {target_actor.actor_label} are more likely to react indirectly than directly."
        )

    def cycle_notes(
        self,
        events: list[ActorInteractionEvent],
        volatility: float,
    ) -> list[str]:
        dominant_kinds = sorted({event.interaction_kind for event in events})
        notes = [
            "Bounded actor-society cycle derived from copied-state actor projections and response projections.",
            "Dominant interaction kinds: " + ", ".join(dominant_kinds[:3]) + ".",
        ]
        if volatility >= 6.0:
            notes.append("Ecosystem volatility is elevated in this interaction cycle.")
        else:
            notes.append("Ecosystem volatility remains bounded in this interaction cycle.")
        return notes
