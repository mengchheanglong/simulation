"""Example packet and result builders."""

from __future__ import annotations

from ..contracts import (
    Assumption, Criterion, EnvironmentFactor, ExternalActorProjection, ExternalActorRelationshipEdge, GoalPacket, KernelSnapshotPacket, LineageRecord, RoleProjection, RunMetadata, ScoreScale, ScoringFramework, SimulationPacket,
)
from ..modeling.scenario_builder import CandidatePlanInput, build_simulation_packet_from_candidates
from ..scoring.engine import BranchComparisonEngine
from .framework_examples import EXAMPLE_RESULT_EVALUATED_AT, build_default_framework


def build_minimal_example_simulation_packet(*, include_external_actors: bool = False) -> SimulationPacket:
    goal = GoalPacket(
        goal_id="goal_minimal_001",
        goal_statement="Choose the next path to test for an early market signal.",
        why_now="The team needs a low-friction decision packet before spending more operator time.",
        constraints=["Keep the next step reversible", "Do not overload the operator this week"],
        success_criteria=[
            "Get one credible demand signal",
            "Keep the team able to change course quickly",
        ],
        time_horizon="30d",
    )
    kernel_snapshot = KernelSnapshotPacket(
        snapshot_id="ksnap_minimal_001",
        captured_at="2026-04-21T09:30:00+07:00",
        copied_state_source="directive_kernel_snapshot",
        system_status_summary="The team can research and prototype, but operator time is limited.",
        org_state={
            "roles": ["researcher", "builder", "operator"],
            "coordination_notes": ["Operator review is the main approval bottleneck."],
        },
        active_capabilities=["customer_research", "rapid_prototyping"],
        current_bottlenecks=["limited operator attention"],
        review_pressure="medium",
        candidate_plan_refs=["scenario_service_probe", "scenario_tool_probe"],
        external_actor_projections=(
            [
                ExternalActorProjection(
                    actor_id="actor_buyer_group",
                    actor_label="Target Buyer Group",
                    actor_type="buyer_group",
                    stance="neutral",
                    influence_level="medium",
                    responsiveness="high",
                    notes=["Fast reactions can change which path should be tested next."],
                )
            ]
            if include_external_actors
            else []
        ),
        source_ref="directive_kernel.snapshot.minimal.2026-04-21T09:30:00+07:00",
    )
    candidate_plans = [
        CandidatePlanInput(
            scenario_id="scenario_service_probe",
            name="Service Probe",
            hypothesis="A narrow manual offer will produce the fastest credible signal.",
            plan_outline=[
                "Interview likely buyers",
                "Offer one narrow manual service",
                "Record what buyers actually ask for",
            ],
            assumptions=[
                Assumption(
                    assumption_id="minimal_a1",
                    statement="Buyers will respond to a narrow high-touch offer before a product exists.",
                    type="market",
                    confidence=0.63,
                    sensitivity="high",
                )
            ],
            resource_profile={"operator_load": "medium", "cash_requirement": "low"},
            source_candidate_ref="candidate_plan:service_probe",
        ),
        CandidatePlanInput(
            scenario_id="scenario_tool_probe",
            name="Tool Probe",
            hypothesis="A lightweight prototype will show whether leverage is worth pursuing now.",
            plan_outline=[
                "Pick one repeatable workflow",
                "Build a thin prototype for that workflow",
                "Ask a small buyer set to react to it",
            ],
            assumptions=[
                Assumption(
                    assumption_id="minimal_b1",
                    statement="A thin prototype can create a useful demand signal without a full product build.",
                    type="market",
                    confidence=0.55,
                    sensitivity="high",
                )
            ],
            resource_profile={"operator_load": "low", "cash_requirement": "medium"},
            source_candidate_ref="candidate_plan:tool_probe",
        ),
    ]
    packet = build_simulation_packet_from_candidates(
        schema_version="sim.v0.packet.1",
        simulation_id="sim_minimal_branch_compare_001",
        decision_question="Which path should we test next with the least coordination overhead?",
        goal=goal,
        kernel_snapshot=kernel_snapshot,
        candidate_plans=candidate_plans,
        scoring_framework=build_default_framework(),
        shared_assumptions=[
            Assumption(
                assumption_id="minimal_shared_1",
                statement="Fast learning is more valuable than polish in the next 30 days.",
                type="market",
                confidence=0.72,
                sensitivity="medium",
            ),
            Assumption(
                assumption_id="minimal_shared_2",
                statement="Operator time is the main limiting factor for the next test.",
                type="resource",
                confidence=0.8,
                sensitivity="high",
            ),
        ],
        requested_by="operator",
        run_metadata=RunMetadata(
            created_at="2026-04-21T09:45:00+07:00",
            purpose="minimal_packet_example",
            notes=["Minimal Simulation Layer packet fixture for fast operator onboarding"],
            random_seed=None,
            lineage=LineageRecord(
                lineage_id="lineage.run_metadata.sim_minimal_branch_compare_001",
                parent_lineage_id="lineage.packet.sim_minimal_branch_compare_001",
                source_kind="run_metadata",
                source_ref="fixtures.build_minimal_example_simulation_packet",
            ),
        ),
        lineage=LineageRecord(
            lineage_id="lineage.packet.sim_minimal_branch_compare_001",
            source_kind="simulation_packet",
            source_ref="fixture:example_minimal_simulation_packet",
        ),
    )
    return packet

def build_example_simulation_packet(*, include_external_actors: bool = False) -> SimulationPacket:
    goal = GoalPacket(
        goal_id="goal_001",
        goal_statement="Validate a sustainable research-driven business path.",
        why_now="The team needs a near-term path with fast learning and controlled burn.",
        constraints=["No live hiring in the next 90 days", "Operator bandwidth is limited"],
        success_criteria=[
            "Obtain a reliable market signal",
            "Preserve reversibility",
            "Avoid operator overload",
        ],
        time_horizon="90d",
        goal_owner="Directive Kernel",
    )
    kernel_snapshot = KernelSnapshotPacket(
        snapshot_id="ksnap_001",
        captured_at="2026-04-21T09:30:00+07:00",
        copied_state_source="directive_kernel_snapshot",
        system_status_summary="Research is strong, product throughput is constrained, operator review time is scarce.",
        org_state={
            "roles": ["strategist", "researcher", "builder", "operator"],
            "coordination_notes": [
                "Builder work waits on operator review",
                "Research produces more options than the team can test",
            ],
        },
        active_capabilities=["customer_research", "rapid_prototyping", "decision_review"],
        current_bottlenecks=["limited operator attention", "unclear go-to-market signal"],
        review_pressure="high",
        candidate_plan_refs=["scenario_service_first", "scenario_tool_first", "scenario_mixed_mode"],
        role_projections=[
            RoleProjection(
                role_id="strategist",
                role_label="Strategist",
                responsibility="Frames offers and prioritizes path choices.",
                current_load="medium",
                capacity="high",
                coordination_mode="collaborative",
                review_authority=False,
                confidence=0.78,
            ),
            RoleProjection(
                role_id="researcher",
                role_label="Researcher",
                responsibility="Reduces uncertainty through interviews and evidence collection.",
                current_load="medium",
                capacity="high",
                coordination_mode="collaborative",
                review_authority=False,
                confidence=0.82,
            ),
            RoleProjection(
                role_id="builder",
                role_label="Builder",
                responsibility="Builds prototypes and repeatable tooling.",
                current_load="high",
                capacity="medium",
                coordination_mode="independent",
                review_authority=False,
                confidence=0.74,
            ),
            RoleProjection(
                role_id="tester",
                role_label="Tester",
                responsibility="Validates risky commitments and quality assumptions.",
                current_load="medium",
                capacity="medium",
                coordination_mode="review_heavy",
                review_authority=True,
                confidence=0.7,
            ),
            RoleProjection(
                role_id="operator",
                role_label="Operator",
                responsibility="Owns review loops and coordination decisions.",
                current_load="high",
                capacity="medium",
                coordination_mode="review_heavy",
                review_authority=True,
                confidence=0.8,
            ),
        ],
        environment_factors=[
            EnvironmentFactor(
                factor_id="env_market_noise",
                label="Market Signal Noise",
                category="market",
                state="buyer feedback is active but noisy",
                impact_level="medium",
                confidence=0.73,
                notes=["Early demand exists, but signal interpretation is still noisy."],
            ),
            EnvironmentFactor(
                factor_id="env_review_delay",
                label="Review Delay Pressure",
                category="timing",
                state="review windows are stretched by operator load",
                impact_level="high",
                confidence=0.81,
                notes=["Approval and review loops may delay action-to-signal timing."],
            ),
            EnvironmentFactor(
                factor_id="env_budget_constraint",
                label="Budget Constraint",
                category="resource",
                state="cash burn must stay controlled over the 90-day window",
                impact_level="medium",
                confidence=0.76,
                notes=["Scenarios with longer signal cycles are less forgiving."],
            ),
        ],
        external_actor_projections=(
            [
                ExternalActorProjection(
                    actor_id="actor_competitor_suite",
                    actor_label="Incumbent Competitor Suite",
                    actor_type="competitor",
                    stance="competitive",
                    influence_level="high",
                    responsiveness="medium",
                    notes=["Can react faster when product-like motion becomes visible."],
                ),
                ExternalActorProjection(
                    actor_id="actor_buyer_segment_ops",
                    actor_label="Operations Buyer Segment",
                    actor_type="buyer_group",
                    stance="neutral",
                    influence_level="medium",
                    responsiveness="high",
                    notes=["Provides fast signal, but adoption standards are inconsistent."],
                ),
                ExternalActorProjection(
                    actor_id="actor_partner_channel",
                    actor_label="Potential Channel Partner",
                    actor_type="partner",
                    stance="supportive",
                    influence_level="medium",
                    responsiveness="medium",
                    notes=["Can amplify distribution if early value is clear."],
                ),
            ]
            if include_external_actors
            else []
        ),
        external_actor_relationships=(
            [
                ExternalActorRelationshipEdge(
                    source_actor_id="actor_competitor_suite",
                    target_actor_id="actor_buyer_segment_ops",
                    relationship_kind="competitive",
                    strength=6.8,
                    notes=["Buyer evaluation shifts quickly when incumbent alternatives become more visible."],
                ),
                ExternalActorRelationshipEdge(
                    source_actor_id="actor_buyer_segment_ops",
                    target_actor_id="actor_partner_channel",
                    relationship_kind="allied",
                    strength=5.6,
                    notes=["Channel interest increases when buyer demand becomes clearer."],
                ),
                ExternalActorRelationshipEdge(
                    source_actor_id="actor_competitor_suite",
                    target_actor_id="actor_partner_channel",
                    relationship_kind="observational",
                    strength=4.1,
                    notes=["The partner tends to watch incumbent movement before committing distribution effort."],
                ),
            ]
            if include_external_actors
            else []
        ),
        source_ref="directive_kernel.snapshot.goal_001.2026-04-21T09:30:00+07:00",
    )
    candidate_plans = [
        CandidatePlanInput(
            scenario_id="scenario_service_first",
            name="Service-First",
            hypothesis="Selling a constrained service will generate faster market signal and fund later product work.",
            plan_outline=[
                "Interview target buyers",
                "Offer one narrow service",
                "Use delivery learnings to shape a repeatable tool",
            ],
            assumptions=[
                Assumption(
                    assumption_id="a1",
                    statement="Prospects will pay for a narrow high-touch offer before a product exists.",
                    type="market",
                    confidence=0.62,
                    sensitivity="high",
                    source_ref="customer_interviews_apr_2026",
                    source_type="interview",
                ),
                Assumption(
                    assumption_id="a2",
                    statement="The operator can sustain delivery and learning loops for one narrow service lane.",
                    type="resource",
                    confidence=0.68,
                    sensitivity="medium",
                    source_type="operator_judgment",
                ),
            ],
            resource_profile={
                "operator_load": "high",
                "cash_requirement": "low",
                "coordination_complexity": "medium",
            },
            role_focus=["strategist", "researcher", "operator"],
            environment_focus=["env_market_noise", "env_review_delay"],
            source_candidate_ref="candidate_plan:service_first",
        ),
        CandidatePlanInput(
            scenario_id="scenario_tool_first",
            name="Tool-First",
            hypothesis="A narrow automation tool will create higher long-term leverage than services if built first.",
            plan_outline=[
                "Define one repeatable workflow",
                "Build a thin-slice automation prototype",
                "Test the prototype with a small user cohort",
            ],
            assumptions=[
                Assumption(
                    assumption_id="b1",
                    statement="Users will adopt a prototype before receiving high-touch service support.",
                    type="market",
                    confidence=0.49,
                    sensitivity="high",
                    source_type="operator_judgment",
                ),
                Assumption(
                    assumption_id="b2",
                    statement="The team can build a useful prototype quickly enough to preserve runway.",
                    type="timing",
                    confidence=0.57,
                    sensitivity="high",
                ),
            ],
            resource_profile={
                "operator_load": "medium",
                "cash_requirement": "medium",
                "coordination_complexity": "medium",
            },
            role_focus=["builder", "tester", "operator"],
            environment_focus=["env_review_delay", "env_budget_constraint"],
            source_candidate_ref="candidate_plan:tool_first",
        ),
        CandidatePlanInput(
            scenario_id="scenario_mixed_mode",
            name="Mixed Mode",
            hypothesis="Combining light service work with a prototype will balance signal speed and leverage.",
            plan_outline=[
                "Run research interviews",
                "Pilot a narrow manual service",
                "Prototype one repeatable internal tool from the service workflow",
            ],
            assumptions=[
                Assumption(
                    assumption_id="c1",
                    statement="A mixed path will not create too much coordination drag for the operator.",
                    type="coordination",
                    confidence=0.55,
                    sensitivity="high",
                ),
                Assumption(
                    assumption_id="c2",
                    statement="Service insights will translate cleanly into one reusable automation step.",
                    type="learning",
                    confidence=0.64,
                    sensitivity="medium",
                    source_type="historical_run",
                ),
            ],
            resource_profile={
                "operator_load": "medium",
                "cash_requirement": "low",
                "coordination_complexity": "high",
            },
            role_focus=["researcher", "builder", "operator"],
            environment_focus=["env_market_noise", "env_review_delay", "env_budget_constraint"],
            source_candidate_ref="candidate_plan:mixed_mode",
        ),
    ]
    packet = build_simulation_packet_from_candidates(
        schema_version="sim.v0.packet.1",
        simulation_id="sim_branch_compare_001",
        decision_question="Which path should we test next to get a credible market signal without overloading the operator?",
        goal=goal,
        kernel_snapshot=kernel_snapshot,
        candidate_plans=candidate_plans,
        scoring_framework=build_default_framework(),
        shared_assumptions=[
            Assumption(
                assumption_id="shared_1",
                statement="The current market still rewards fast learning loops over polished positioning.",
                type="market",
                confidence=0.7,
                sensitivity="medium",
                source_type="operator_judgment",
            ),
            Assumption(
                assumption_id="shared_2",
                statement="Operator attention will remain the main limiting factor over the next 90 days.",
                type="resource",
                confidence=0.78,
                sensitivity="high",
                source_type="historical_run",
            ),
        ],
        requested_by="operator",
        run_metadata=RunMetadata(
            created_at="2026-04-21T09:45:00+07:00",
            purpose="branch_comparison",
            notes=["Initial Simulation Layer v0 packet fixture"],
            random_seed=None,
            lineage=LineageRecord(
                lineage_id="lineage.run_metadata.sim_branch_compare_001",
                parent_lineage_id="lineage.packet.sim_branch_compare_001",
                source_kind="run_metadata",
                source_ref="fixtures.build_example_simulation_packet",
            ),
        ),
        lineage=LineageRecord(
            lineage_id="lineage.packet.sim_branch_compare_001",
            source_kind="simulation_packet",
            source_ref="fixture:example_simulation_packet",
        ),
    )
    return packet

def build_example_simulation_result(*, include_external_actors: bool = False):
    engine = BranchComparisonEngine(enable_external_actor_preview=include_external_actors)
    result = engine.evaluate(build_example_simulation_packet(include_external_actors=include_external_actors))
    result.evaluated_at = EXAMPLE_RESULT_EVALUATED_AT
    return result

