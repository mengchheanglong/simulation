from simulation_layer.scoring.engine import BranchComparisonEngine
from simulation_layer.examples.fixtures import build_example_simulation_packet
from simulation_layer.modeling.role_model import RoleInteractionModel
from simulation_layer.scoring.config import build_default_branch_scoring_config


def test_role_interaction_model_detects_primary_and_constrained_roles() -> None:
    packet = build_example_simulation_packet()
    scenario = next(item for item in packet.scenarios if item.scenario_id == "scenario_mixed_mode")
    model = RoleInteractionModel(build_default_branch_scoring_config())

    assessment = model.assess(
        packet,
        scenario,
        burdens={"operator": 5.0, "cash": 2.0, "coordination": 8.0},
    )

    assert assessment.primary_roles == ["researcher", "builder", "operator"]
    assert "builder" in assessment.constrained_roles
    assert "operator" in assessment.constrained_roles
    assert assessment.coordination_cost > 0.0
    assert assessment.throughput_pressure > 0.0


def test_engine_emits_role_interaction_on_every_scenario_result() -> None:
    result = BranchComparisonEngine().evaluate(build_example_simulation_packet())

    for scenario_result in result.scenario_results:
        assert scenario_result.role_interaction.primary_roles
        assert scenario_result.role_interaction.interaction_notes
