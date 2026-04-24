"""Deterministic copied-state external actor relationship graph modeling."""

from __future__ import annotations

from ..contracts import (
    ActorRelationshipEdgeSummary,
    ActorRelationshipGraphAssessment,
    ActorResponseProjection,
    ExternalActorProjection,
    ExternalActorRelationshipEdge,
)


class ActorRelationshipGraphModel:
    """Build a bounded relationship graph from copied-state actor relationships."""

    def build_assessment(
        self,
        actors: list[ExternalActorProjection],
        responses: list[ActorResponseProjection],
        snapshot_edges: list[ExternalActorRelationshipEdge],
    ) -> ActorRelationshipGraphAssessment:
        actor_by_id = {actor.actor_id: actor for actor in actors}
        response_by_id = {response.actor_id: response for response in responses}
        actor_ids = sorted(actor_by_id)

        if len(actor_ids) < 2:
            return ActorRelationshipGraphAssessment(
                connected_actor_ids=actor_ids,
                relationship_edges=[],
                support_edge_count=0,
                pressure_edge_count=0,
                highest_centrality_actor_ids=actor_ids,
                graph_notes=["Too few copied-state actors were selected to form a relationship graph."],
            )

        explicit_edges = {
            tuple(sorted((edge.source_actor_id, edge.target_actor_id))): edge
            for edge in snapshot_edges
            if edge.source_actor_id in actor_by_id and edge.target_actor_id in actor_by_id
        }

        relationship_edges: list[ActorRelationshipEdgeSummary] = []
        for index, source_id in enumerate(actor_ids):
            for target_id in actor_ids[index + 1 :]:
                pair_key = tuple(sorted((source_id, target_id)))
                explicit_edge = explicit_edges.get(pair_key)
                if explicit_edge is not None:
                    relationship_edges.append(
                        self._build_explicit_edge_summary(
                            explicit_edge,
                            actor_by_id[source_id],
                            actor_by_id[target_id],
                        )
                    )
                    continue

                inferred_edge = self._build_inferred_edge_summary(
                    actor_by_id[source_id],
                    actor_by_id[target_id],
                    response_by_id.get(source_id),
                    response_by_id.get(target_id),
                )
                if inferred_edge is not None:
                    relationship_edges.append(inferred_edge)

        support_edge_count = sum(1 for edge in relationship_edges if edge.effect_direction == "support")
        pressure_edge_count = sum(
            1 for edge in relationship_edges if edge.effect_direction in {"pressure", "constraint"}
        )

        centrality_by_actor = {actor_id: 0.0 for actor_id in actor_ids}
        for edge in relationship_edges:
            centrality_by_actor[edge.source_actor_id] += edge.strength
            centrality_by_actor[edge.target_actor_id] += edge.strength
        highest_centrality_actor_ids = self._select_highest_centrality_actor_ids(centrality_by_actor)

        return ActorRelationshipGraphAssessment(
            connected_actor_ids=actor_ids,
            relationship_edges=relationship_edges,
            support_edge_count=support_edge_count,
            pressure_edge_count=pressure_edge_count,
            highest_centrality_actor_ids=highest_centrality_actor_ids,
            graph_notes=self._build_graph_notes(
                relationship_edges=relationship_edges,
                explicit_edge_count=len(explicit_edges),
                support_edge_count=support_edge_count,
                pressure_edge_count=pressure_edge_count,
            ),
        )

    def _build_explicit_edge_summary(
        self,
        edge: ExternalActorRelationshipEdge,
        source_actor: ExternalActorProjection,
        target_actor: ExternalActorProjection,
    ) -> ActorRelationshipEdgeSummary:
        effect_direction = self._relationship_effect_direction(edge.relationship_kind)
        return ActorRelationshipEdgeSummary(
            source_actor_id=edge.source_actor_id,
            target_actor_id=edge.target_actor_id,
            relationship_kind=edge.relationship_kind,
            effect_direction=effect_direction,
            strength=round(edge.strength, 4),
            source_kind="copied_state",
            rationale=self._explicit_edge_rationale(edge, source_actor, target_actor, effect_direction),
        )

    def _build_inferred_edge_summary(
        self,
        source_actor: ExternalActorProjection,
        target_actor: ExternalActorProjection,
        source_response: ActorResponseProjection | None,
        target_response: ActorResponseProjection | None,
    ) -> ActorRelationshipEdgeSummary | None:
        relationship_kind = self._infer_relationship_kind(source_actor, target_actor)
        if relationship_kind is None:
            return None

        effect_direction = self._relationship_effect_direction(relationship_kind)
        base_strength = 4.0
        if source_response is not None:
            base_strength += source_response.response_intensity * 0.18
        if target_response is not None:
            base_strength += target_response.response_intensity * 0.18
        strength = round(min(8.5, max(2.5, base_strength)), 4)

        return ActorRelationshipEdgeSummary(
            source_actor_id=source_actor.actor_id,
            target_actor_id=target_actor.actor_id,
            relationship_kind=relationship_kind,
            effect_direction=effect_direction,
            strength=strength,
            source_kind="inferred",
            rationale=self._inferred_edge_rationale(source_actor, target_actor, relationship_kind),
        )

    def _infer_relationship_kind(
        self,
        source_actor: ExternalActorProjection,
        target_actor: ExternalActorProjection,
    ) -> str | None:
        actor_types = {source_actor.actor_type, target_actor.actor_type}
        stances = {source_actor.stance, target_actor.stance}

        if "competitor" in actor_types:
            return "competitive"
        if actor_types == {"partner", "buyer_group"} or actor_types == {"partner", "platform"}:
            return "allied"
        if "regulator" in actor_types and "buyer_group" in actor_types:
            return "dependent"
        if "supportive" in stances and "competitive" not in stances:
            return "allied"
        if "constraining" in stances:
            return "dependent"
        return "observational"

    def _relationship_effect_direction(self, relationship_kind: str) -> str:
        return {
            "allied": "support",
            "competitive": "pressure",
            "dependent": "constraint",
            "observational": "neutral",
        }[relationship_kind]

    def _explicit_edge_rationale(
        self,
        edge: ExternalActorRelationshipEdge,
        source_actor: ExternalActorProjection,
        target_actor: ExternalActorProjection,
        effect_direction: str,
    ) -> str:
        if edge.notes:
            return edge.notes[0]
        return (
            f"Copied-state relationship between {source_actor.actor_label} and {target_actor.actor_label} "
            f"indicates {effect_direction} pressure in the external actor graph."
        )

    def _inferred_edge_rationale(
        self,
        source_actor: ExternalActorProjection,
        target_actor: ExternalActorProjection,
        relationship_kind: str,
    ) -> str:
        return (
            f"Inferred {relationship_kind} relationship from copied-state actor types and stances for "
            f"{source_actor.actor_label} and {target_actor.actor_label}."
        )

    def _select_highest_centrality_actor_ids(self, centrality_by_actor: dict[str, float]) -> list[str]:
        if not centrality_by_actor:
            return []
        highest = max(centrality_by_actor.values())
        return sorted(
            actor_id for actor_id, score in centrality_by_actor.items() if round(score, 4) == round(highest, 4)
        )

    def _build_graph_notes(
        self,
        *,
        relationship_edges: list[ActorRelationshipEdgeSummary],
        explicit_edge_count: int,
        support_edge_count: int,
        pressure_edge_count: int,
    ) -> list[str]:
        if not relationship_edges:
            return ["No copied-state or inferred external actor relationships were strong enough to summarize."]

        notes = [
            "Relationship graph is bounded to the primary copied-state actors selected for this scenario.",
            (
                f"Graph includes {len(relationship_edges)} edges with {support_edge_count} support edges and "
                f"{pressure_edge_count} pressure-or-constraint edges."
            ),
        ]
        if explicit_edge_count:
            notes.append("Copied-state relationship edges were preferred when available.")
        else:
            notes.append("All relationship edges were inferred from copied-state actor roles and stances.")
        return notes
