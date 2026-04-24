from simulation_layer.scoring.engine import BranchComparisonEngine
from simulation_layer.examples.fixtures import build_example_simulation_packet


def test_shadow_execution_trace_exposes_bounded_branch_divergence() -> None:
    result = BranchComparisonEngine().evaluate(build_example_simulation_packet())

    for scenario_result in result.scenario_results:
        assert scenario_result.shadow_execution_trace[0].phase_adaptation_status == "none"
        assert any(
            step.phase_adaptation_status in {"applied", "capped"}
            for step in scenario_result.shadow_execution_trace[1:]
        )
        for step in scenario_result.shadow_execution_trace:
            branch_kinds = {branch.branch_kind for branch in step.branch_outcomes}
            assert branch_kinds == {"early_signal", "assumption_failure"}

            early_signal = next(branch for branch in step.branch_outcomes if branch.branch_kind == "early_signal")
            assumption_failure = next(
                branch for branch in step.branch_outcomes if branch.branch_kind == "assumption_failure"
            )

            assert early_signal.projected_confidence >= step.confidence_after_step
            assert early_signal.projected_risk <= step.cumulative_risk
            assert assumption_failure.projected_confidence <= step.confidence_after_step
            assert assumption_failure.projected_risk >= step.cumulative_risk
            if step.branch_selected_adjustment is not None:
                assert step.branch_selected_adjustment.selected_branch_kind in {
                    "early_signal",
                    "assumption_failure",
                }
                assert step.branch_selected_adjustment.adaptation_status in {"none", "applied", "capped"}


def test_shadow_execution_adaptive_phase_propagation_is_deterministic() -> None:
    packet = build_example_simulation_packet()
    first = BranchComparisonEngine().evaluate(packet)
    second = BranchComparisonEngine().evaluate(packet)

    for first_result, second_result in zip(first.scenario_results, second.scenario_results):
        assert first_result.shadow_execution_trace == second_result.shadow_execution_trace


def test_external_actor_preview_changes_shadow_trace_when_enabled() -> None:
    packet = build_example_simulation_packet(include_external_actors=True)
    baseline = BranchComparisonEngine().evaluate(packet)
    actor_preview = BranchComparisonEngine(enable_external_actor_preview=True).evaluate(packet)

    for baseline_result, actor_result in zip(baseline.scenario_results, actor_preview.scenario_results):
        assert baseline_result.shadow_execution_trace != actor_result.shadow_execution_trace
        assert actor_result.external_actor_assessment is not None
        assert actor_result.external_actor_assessment.actor_responses
        assert any(
            "external" in note.lower()
            for step in actor_result.shadow_execution_trace
            for note in step.notes
        )


def test_external_actor_preview_strengthens_failure_branch_pressure() -> None:
    packet = build_example_simulation_packet(include_external_actors=True)
    result = BranchComparisonEngine(enable_external_actor_preview=True).evaluate(packet)

    for scenario_result in result.scenario_results:
        for step in scenario_result.shadow_execution_trace:
            failure_branch = next(
                branch for branch in step.branch_outcomes if branch.branch_kind == "assumption_failure"
            )
            if scenario_result.external_actor_assessment is not None and (
                scenario_result.external_actor_assessment.competition_pressure > 0
                or scenario_result.external_actor_assessment.adoption_friction > 0
            ):
                assert failure_branch.projected_risk >= step.cumulative_risk
                assert failure_branch.projected_confidence <= step.confidence_after_step


def test_external_actor_preview_surfaces_near_term_response_kinds_in_trace_notes() -> None:
    packet = build_example_simulation_packet(include_external_actors=True)
    result = BranchComparisonEngine(enable_external_actor_preview=True).evaluate(packet)

    assert any(
        "bounded actor responses in play" in note.lower()
        for scenario_result in result.scenario_results
        for step in scenario_result.shadow_execution_trace
        for note in step.notes
    )
    assert any(
        "actor-society interactions in play" in note.lower()
        for scenario_result in result.scenario_results
        for step in scenario_result.shadow_execution_trace
        for note in step.notes
    )
