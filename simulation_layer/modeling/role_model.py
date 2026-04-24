"""Deterministic copied-state role interaction model for Simulation Layer v1."""

from __future__ import annotations

from ..contracts import (
    KernelSnapshotPacket,
    RoleInteractionAssessment,
    RoleProjection,
    ScenarioPacket,
    SimulationPacket,
)
from ..scoring.config import BranchScoringConfig


class RoleInteractionModel:
    """Estimate bounded role coordination and review friction from copied org state."""

    def __init__(self, config: BranchScoringConfig):
        self.config = config

    def assess(
        self,
        packet: SimulationPacket,
        scenario: ScenarioPacket,
        burdens: dict[str, float],
    ) -> RoleInteractionAssessment:
        projections = self.role_lookup(packet.kernel_snapshot)
        primary_roles = self.primary_roles(packet.kernel_snapshot, scenario, projections)
        constrained_roles = self.constrained_roles(primary_roles, projections)
        coordination_cost = self.coordination_cost(packet, primary_roles, projections, burdens)
        throughput_pressure = self.throughput_pressure(packet, primary_roles, constrained_roles, projections)
        review_bottleneck = self.review_bottleneck(packet, primary_roles, constrained_roles, projections)
        interaction_notes = self.interaction_notes(primary_roles, constrained_roles, projections, coordination_cost)
        assessment = RoleInteractionAssessment(
            primary_roles=primary_roles,
            constrained_roles=constrained_roles,
            coordination_cost=round(coordination_cost, 4),
            throughput_pressure=round(throughput_pressure, 4),
            review_bottleneck=review_bottleneck,
            interaction_notes=interaction_notes,
        )
        assessment.validate()
        return assessment

    def role_lookup(self, snapshot: KernelSnapshotPacket) -> dict[str, RoleProjection]:
        if snapshot.role_projections:
            return {role.role_id: role for role in snapshot.role_projections}

        roles = snapshot.org_state.get("roles", [])
        if not isinstance(roles, list):
            return {}
        return {
            role_id: RoleProjection(
                role_id=str(role_id),
                role_label=self.default_role_label(str(role_id)),
                responsibility=f"Fallback copied-state projection for {role_id}.",
                current_load="medium",
                capacity="medium",
                coordination_mode=self.default_coordination_mode(str(role_id)),
                review_authority=str(role_id).lower() in {"operator", "tester", "evaluator"},
                confidence=self.config.role_model.default_role_confidence,
            )
            for role_id in roles
        }

    def primary_roles(
        self,
        snapshot: KernelSnapshotPacket,
        scenario: ScenarioPacket,
        projections: dict[str, RoleProjection],
    ) -> list[str]:
        if scenario.role_focus:
            return [role_id for role_id in scenario.role_focus if role_id in projections] or list(scenario.role_focus)

        text = " ".join([scenario.name, scenario.hypothesis, *scenario.plan_outline]).lower()
        inferred: list[str] = []
        if any(word in text for word in {"research", "interview", "feedback"}):
            inferred.append("researcher")
        if any(word in text for word in {"tool", "build", "prototype", "automation", "product"}):
            inferred.append("builder")
        if any(word in text for word in {"validate", "test", "pilot"}):
            inferred.append("tester")
        if any(word in text for word in {"service", "offer", "buyer", "market"}):
            inferred.append("strategist")
        if snapshot.review_pressure.strip().lower() == "high":
            inferred.append("operator")

        if not inferred:
            inferred.extend(list(projections)[:2] or ["operator"])
        return self._dedupe(inferred)

    def constrained_roles(
        self,
        primary_roles: list[str],
        projections: dict[str, RoleProjection],
    ) -> list[str]:
        constrained: list[str] = []
        for role_id in primary_roles:
            role = projections.get(role_id)
            if role is None:
                continue
            load_rank = self.load_rank(role.current_load)
            capacity_rank = self.load_rank(role.capacity)
            mode_penalty = self.config.role_model.coordination_mode_penalty.get(role.coordination_mode, 0.0)
            if (load_rank + mode_penalty) >= (capacity_rank + 0.75):
                constrained.append(role_id)
        return constrained

    def coordination_cost(
        self,
        packet: SimulationPacket,
        primary_roles: list[str],
        projections: dict[str, RoleProjection],
        burdens: dict[str, float],
    ) -> float:
        cost = 1.4 + max(0, len(primary_roles) - 1) * 1.15
        for role_id in primary_roles:
            role = projections.get(role_id)
            if role is not None:
                cost += self.config.role_model.coordination_mode_penalty.get(role.coordination_mode, 0.0)
        cost += max(0.0, burdens["coordination"] - self.config.burdens.default_burden) * 0.35
        if packet.kernel_snapshot.review_pressure.strip().lower() == "high":
            cost += 0.9
        return max(0.0, min(10.0, cost))

    def throughput_pressure(
        self,
        packet: SimulationPacket,
        primary_roles: list[str],
        constrained_roles: list[str],
        projections: dict[str, RoleProjection],
    ) -> float:
        pressure = 2.0 + (len(constrained_roles) * 1.25)
        for role_id in primary_roles:
            role = projections.get(role_id)
            if role is not None:
                pressure += max(0.0, self.load_rank(role.current_load) - self.load_rank(role.capacity)) * 0.9
        pressure += self.config.role_model.review_pressure_throughput_penalty.get(
            packet.kernel_snapshot.review_pressure.strip().lower(),
            self.config.role_model.default_review_pressure_throughput_penalty,
        )
        return max(0.0, min(10.0, pressure))

    def review_bottleneck(
        self,
        packet: SimulationPacket,
        primary_roles: list[str],
        constrained_roles: list[str],
        projections: dict[str, RoleProjection],
    ) -> str:
        for role_id in primary_roles:
            role = projections.get(role_id)
            if role is None:
                continue
            if role.review_authority and role_id in constrained_roles:
                return f"{role.role_label} is a likely review bottleneck under the copied-state load projection."
        if packet.kernel_snapshot.review_pressure.strip().lower() == "high":
            return "Review pressure is high, so operator-facing handoffs are likely to slow scenario throughput."
        return "No dominant review bottleneck is projected from the copied org-state slice."

    def interaction_notes(
        self,
        primary_roles: list[str],
        constrained_roles: list[str],
        projections: dict[str, RoleProjection],
        coordination_cost: float,
    ) -> list[str]:
        notes: list[str] = []
        if "researcher" in primary_roles and "builder" in primary_roles:
            notes.append("Research-to-build handoffs matter in this scenario.")
        if "strategist" in primary_roles and "operator" in primary_roles:
            notes.append("Strategy and operator review loops can become a coordination gate.")
        if "tester" in primary_roles:
            notes.append("Testing and validation roles can slow unsafe commitments while improving evidence quality.")
        if constrained_roles:
            labels = [projections.get(role_id).role_label if projections.get(role_id) else role_id for role_id in constrained_roles]
            notes.append(f"Constrained roles: {', '.join(labels)}.")
        if coordination_cost >= 6.0:
            notes.append("Coordination cost is materially high relative to the current org projection.")
        return notes or ["Role interaction remains bounded in the current copied-state projection."]

    def load_rank(self, value: str) -> float:
        return self.config.role_model.load_rank.get(value.strip().lower(), 2.0)

    def default_role_label(self, role_id: str) -> str:
        return role_id.replace("_", " ").title()

    def default_coordination_mode(self, role_id: str) -> str:
        normalized = role_id.strip().lower()
        if normalized in {"operator", "tester", "evaluator"}:
            return "review_heavy"
        if normalized in {"strategist", "researcher"}:
            return "collaborative"
        return "independent"

    def _dedupe(self, values: list[str]) -> list[str]:
        seen: set[str] = set()
        ordered: list[str] = []
        for value in values:
            if value not in seen:
                seen.add(value)
                ordered.append(value)
        return ordered
