"""Deterministic branch comparison engine for Simulation Layer v0."""

from __future__ import annotations

from ..contracts import SimulationPacket, SimulationResultPacket
from ..outputs.reports import SimulationResultComposer
from .config import BranchScoringConfig, build_default_branch_scoring_config
from .policies import BranchScoringPolicies
from ..version import SIMULATOR_VERSION


class BranchComparisonEngine:
    """Deterministic scorer for bounded branch comparison in v0."""

    def __init__(
        self,
        simulator_version: str = SIMULATOR_VERSION,
        config: BranchScoringConfig | None = None,
        *,
        enable_external_actor_preview: bool = False,
    ):
        self.simulator_version = simulator_version
        self.config = config or build_default_branch_scoring_config()
        self.enable_external_actor_preview = enable_external_actor_preview
        self.scoring_policies = BranchScoringPolicies(
            self.config,
            enable_external_actor_preview=enable_external_actor_preview,
        )
        self.result_composer = SimulationResultComposer(self.simulator_version, self.config)

    def evaluate(self, packet: SimulationPacket) -> SimulationResultPacket:
        packet.validate()
        scenario_results = [
            self.scoring_policies.evaluate_scenario(packet, scenario)
            for scenario in packet.scenarios
        ]
        return self.result_composer.compose(packet, scenario_results)
