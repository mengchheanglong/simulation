from simulation_layer.scoring.engine import BranchComparisonEngine
from simulation_layer.modeling.environment_model import EnvironmentModel
from simulation_layer.examples.fixtures import build_example_simulation_packet
from simulation_layer.scoring.config import build_default_branch_scoring_config


def test_environment_model_detects_primary_factors_and_delay_pressure() -> None:
    packet = build_example_simulation_packet()
    scenario = next(item for item in packet.scenarios if item.scenario_id == "scenario_tool_first")
    model = EnvironmentModel(build_default_branch_scoring_config())

    assessment = model.assess(packet, scenario)

    assert assessment.primary_factors == ["env_review_delay", "env_budget_constraint"]
    assert assessment.delay_risk_score > 0.0
    assert assessment.assessment_notes


def test_engine_emits_environment_assessment_on_every_scenario_result() -> None:
    result = BranchComparisonEngine().evaluate(build_example_simulation_packet())

    for scenario_result in result.scenario_results:
        assert scenario_result.environment_assessment.primary_factors
        assert scenario_result.environment_assessment.assessment_notes
        assert scenario_result.weighted_score_range.low <= scenario_result.weighted_score_range.expected <= scenario_result.weighted_score_range.high
        assert scenario_result.projected_signal_window.low <= scenario_result.projected_signal_window.expected <= scenario_result.projected_signal_window.high
        assert scenario_result.progression_steps
        assert scenario_result.shadow_execution_trace
        assert scenario_result.shadow_execution_trace[-1].cumulative_progress >= scenario_result.shadow_execution_trace[0].cumulative_progress
        assert 0.0 <= scenario_result.shadow_execution_trace[-1].confidence_after_step <= 1.0
        assert all(len(step.branch_outcomes) == 2 for step in scenario_result.shadow_execution_trace)
        assert scenario_result.shadow_execution_trace[0].phase_adaptation_status == "none"
        assert all(
            step.phase_adaptation_status in {"none", "applied", "capped"}
            for step in scenario_result.shadow_execution_trace
        )
