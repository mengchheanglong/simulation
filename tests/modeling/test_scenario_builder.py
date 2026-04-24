from simulation_layer.contracts import (
    Assumption,
    Criterion,
    GoalPacket,
    KernelSnapshotPacket,
    LineageRecord,
    RunMetadata,
    ScoreScale,
    ScoringFramework,
)
from simulation_layer.modeling.scenario_builder import (
    CandidatePlanInput,
    build_scenarios,
    build_simulation_packet_from_candidates,
    normalize_candidate_plan,
)


def test_candidate_plan_input_normalizes_into_canonical_scenario_packet() -> None:
    candidate = CandidatePlanInput(
        name="Mixed Mode Pilot",
        hypothesis="A mixed mode path balances signal speed and leverage.",
        plan_outline="  Run interviews\n\n Pilot a manual service \nPrototype one internal tool  ",
        assumptions=[
            {
                "assumption_id": "raw_1",
                "statement": "Operators can sustain a mixed test loop.",
                "type": "resource",
                "confidence": 0.61,
                "sensitivity": "high",
            }
        ],
        resource_profile={"operator_load": "high"},
    )

    scenario = normalize_candidate_plan(candidate, default_time_horizon="90d")

    assert scenario.scenario_id == "scenario_mixed_mode_pilot"
    assert scenario.plan_outline == [
        "Run interviews",
        "Pilot a manual service",
        "Prototype one internal tool",
    ]
    assert scenario.time_horizon == "90d"
    assert scenario.resource_profile == {
        "operator_load": "high",
        "cash_requirement": "medium",
        "coordination_complexity": "medium",
    }
    assert scenario.source_candidate_ref == "scenario_mixed_mode_pilot"
    assert isinstance(scenario.assumptions[0], Assumption)


def test_build_scenarios_makes_duplicate_generated_ids_unique() -> None:
    candidates = [
        CandidatePlanInput(
            name="Service First",
            hypothesis="First path.",
            plan_outline=["Talk to buyers"],
            assumptions=[
                Assumption(
                    assumption_id="a1",
                    statement="Buyers will respond.",
                    type="market",
                    confidence=0.6,
                    sensitivity="medium",
                )
            ],
        ),
        CandidatePlanInput(
            name="Service First",
            hypothesis="Second path.",
            plan_outline=["Run a pilot"],
            assumptions=[
                Assumption(
                    assumption_id="a2",
                    statement="A pilot will produce learning.",
                    type="learning",
                    confidence=0.7,
                    sensitivity="medium",
                )
            ],
        ),
    ]

    scenarios = build_scenarios(candidates, default_time_horizon="30d")

    assert [scenario.scenario_id for scenario in scenarios] == [
        "scenario_service_first",
        "scenario_service_first_2",
    ]


def test_build_simulation_packet_from_candidates_creates_valid_packet() -> None:
    packet = build_simulation_packet_from_candidates(
        schema_version="sim.v0.packet.1",
        simulation_id="sim_builder_001",
        decision_question="Which test should run next?",
        goal=GoalPacket(
            goal_id="goal_builder",
            goal_statement="Learn quickly without overcommitting.",
            why_now="The current branch needs a bounded next move.",
            constraints=["Small team"],
            success_criteria=["Fast signal"],
            time_horizon="30d",
        ),
        kernel_snapshot=KernelSnapshotPacket(
            snapshot_id="snapshot_builder",
            captured_at="2026-04-21T10:00:00+07:00",
            copied_state_source="directive_kernel_snapshot",
            system_status_summary="Operator bandwidth is tight.",
            org_state={"roles": ["operator", "builder"]},
            active_capabilities=["research"],
            current_bottlenecks=["operator attention"],
            review_pressure="medium",
            candidate_plan_refs=["scenario_a", "scenario_b"],
        ),
        candidate_plans=[
            CandidatePlanInput(
                scenario_id="scenario_a",
                name="Scenario A",
                hypothesis="A narrow test is faster.",
                plan_outline=["Run one interview loop"],
                assumptions=[
                    Assumption(
                        assumption_id="a",
                        statement="Interview signal will be useful.",
                        type="learning",
                        confidence=0.7,
                        sensitivity="medium",
                    )
                ],
            ),
            CandidatePlanInput(
                scenario_id="scenario_b",
                name="Scenario B",
                hypothesis="A prototype could help.",
                plan_outline=["Build one thin slice"],
                assumptions=[
                    Assumption(
                        assumption_id="b",
                        statement="Prototype users will respond.",
                        type="market",
                        confidence=0.6,
                        sensitivity="high",
                    )
                ],
            ),
        ],
        scoring_framework=ScoringFramework(
            framework_id="simple",
            criteria=[
                Criterion(
                    criterion_id="progress",
                    label="Progress",
                    description="Progress toward the goal.",
                    weight=1.0,
                    direction="higher_is_better",
                )
            ],
            aggregation_method="weighted_sum",
            confidence_method="assumption_weighted_confidence",
            score_scale=ScoreScale(min=0.0, max=10.0),
        ),
        shared_assumptions=[],
        requested_by="operator",
        run_metadata=RunMetadata(
            created_at="2026-04-21T10:05:00+07:00",
            purpose="builder_test",
            notes=[],
            random_seed=None,
            lineage=LineageRecord(
                lineage_id="lineage.run_metadata.sim_builder_001",
                parent_lineage_id="lineage.packet.sim_builder_001",
                source_kind="run_metadata",
                source_ref="test_builder",
            ),
        ),
        lineage=LineageRecord(
            lineage_id="lineage.packet.sim_builder_001",
            source_kind="simulation_packet",
            source_ref="test_builder_packet",
        ),
    )

    packet.validate()
    assert [scenario.scenario_id for scenario in packet.scenarios] == ["scenario_a", "scenario_b"]
    assert packet.lineage.lineage_id == "lineage.packet.sim_builder_001"
