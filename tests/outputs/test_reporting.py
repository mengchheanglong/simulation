from simulation_layer.scoring.engine import BranchComparisonEngine
from simulation_layer.examples.fixtures import build_example_simulation_packet
from simulation_layer.outputs.reports import (
    SimulationResultComposer,
    build_agent_decision_contract,
    build_calibration_follow_up_view,
    build_decision_summary_view,
    build_operator_brief,
    render_operator_brief_markdown,
    build_risk_review_view,
    build_verbose_result_report,
)
from simulation_layer.examples.fixtures import build_example_calibration_report


def test_reporting_composer_reproduces_engine_result_shape() -> None:
    packet = build_example_simulation_packet()
    engine = BranchComparisonEngine()
    result = engine.evaluate(packet)

    recomposed = SimulationResultComposer(engine.simulator_version, engine.config).compose(
        packet,
        result.scenario_results,
        evaluated_at=result.evaluated_at,
    )

    assert recomposed.to_dict() == result.to_dict()


def test_every_criterion_score_includes_a_rationale_trace() -> None:
    packet = build_example_simulation_packet()
    result = BranchComparisonEngine().evaluate(packet)

    for scenario_result in result.scenario_results:
        for score in scenario_result.scores:
            assert score.rationale


def test_decision_summary_view_highlights_favored_scenario() -> None:
    result = BranchComparisonEngine().evaluate(build_example_simulation_packet())
    view = build_decision_summary_view(result)

    assert view["favored_scenario_id"] == "scenario_mixed_mode"
    assert view["decision_summary"]["recommended_path"] == "scenario_mixed_mode"
    assert view["role_interaction"]["primary_roles"]
    assert view["environment_assessment"]["primary_factors"]
    assert view["weighted_score_range"]["label"]
    assert view["projected_signal_window"]["unit"] == "days"
    assert "phase_adaptation_overview" in view
    assert "queued_adjustments" in view["phase_adaptation_overview"]
    assert view["branch_watchpoints"]
    assert all(item["branch_kind"] == "assumption_failure" for item in view["branch_watchpoints"])
    assert view["recommended_validation_step"]["name"]
    assert view["lineage"]["result_lineage_id"].endswith(".result")


def test_operator_brief_is_concise_and_decision_first() -> None:
    packet = build_example_simulation_packet()
    result = BranchComparisonEngine().evaluate(packet)
    brief = build_operator_brief(packet, result)
    rendered = render_operator_brief_markdown(brief)

    assert brief["brief"]["recommended_path"] == "scenario_mixed_mode"
    assert brief["brief"]["top_decision_assumptions"]
    assert brief["brief"]["top_watchpoints"]
    assert brief["brief"]["recommended_validation_step"]["name"]
    assert "Recommended path:" in rendered
    assert "Decision-Driving Assumptions" in rendered


def test_agent_decision_contract_is_machine_facing_and_stable() -> None:
    packet = build_example_simulation_packet()
    result = BranchComparisonEngine().evaluate(packet)
    contract = build_agent_decision_contract(packet, result)

    assert contract["decision"]["recommended_path"] == "scenario_mixed_mode"
    assert contract["decision"]["question"] == packet.decision_question
    assert contract["key_reasons"]
    assert contract["top_assumptions"]
    assert "mission_control_bundle" in contract["stable_artifact_refs"]
    assert contract["recommended_next_action"]["name"]


def test_risk_review_view_covers_each_scenario() -> None:
    result = BranchComparisonEngine().evaluate(build_example_simulation_packet())
    view = build_risk_review_view(result)

    assert len(view["scenario_risk_reviews"]) == len(result.scenario_results)
    assert all(item["breaks_first"] for item in view["scenario_risk_reviews"])
    assert all("primary_roles" in item for item in view["scenario_risk_reviews"])
    assert all("primary_factors" in item for item in view["scenario_risk_reviews"])
    assert all("projected_signal_window" in item for item in view["scenario_risk_reviews"])
    assert view["lineage"]["source_packet_lineage_id"] == result.source_packet_lineage_id


def test_calibration_follow_up_view_surfaces_priority_patterns() -> None:
    view = build_calibration_follow_up_view(build_example_calibration_report())

    assert view["observed_records"] == 3
    assert view["calibration_readiness"]["status"] == "needs_attention"
    assert view["actor_response_health"]["observed_actor_response_records"] == 0
    assert "score_mismatch" in view["mismatch_breakdown"]
    assert "actor_response_mismatch" in view["mismatch_breakdown"]
    assert view["priority_patterns"]
    assert view["follow_up_actions"]
    assert view["lineage"]["lineage_id"].startswith("calibration_report.")


def test_verbose_report_surfaces_shadow_execution_trace() -> None:
    result = BranchComparisonEngine().evaluate(build_example_simulation_packet())
    report = build_verbose_result_report(result)

    scenario_reports = report["scenario_reports"]
    assert scenario_reports
    assert all(item["shadow_execution_trace"] for item in scenario_reports)
    assert all(
        len(step["branch_outcomes"]) == 2
        for item in scenario_reports
        for step in item["shadow_execution_trace"]
    )
    assert all(
        "phase_adaptation_status" in step and "branch_selected_adjustment" in step
        for item in scenario_reports
        for step in item["shadow_execution_trace"]
    )
    assert all(
        item["shadow_execution_trace"][-1]["cumulative_progress"]
        >= item["shadow_execution_trace"][0]["cumulative_progress"]
        for item in scenario_reports
    )


def test_decision_and_verbose_reports_surface_external_actor_preview_when_enabled() -> None:
    result = BranchComparisonEngine(enable_external_actor_preview=True).evaluate(
        build_example_simulation_packet(include_external_actors=True)
    )

    decision_view = build_decision_summary_view(result)
    verbose_view = build_verbose_result_report(result)
    risk_view = build_risk_review_view(result)

    assert decision_view["external_actor_assessment"] is not None
    assert decision_view["external_actor_assessment"]["primary_actors"]
    assert decision_view["external_actor_assessment"]["actor_responses"]
    assert decision_view["external_actor_assessment"]["interaction_cycle_kinds"]
    assert any(
        item["external_actor_assessment"] is not None
        for item in verbose_view["scenario_reports"]
    )
    assert any(
        item["external_actor_assessment"]["actor_responses"]
        for item in verbose_view["scenario_reports"]
        if item["external_actor_assessment"] is not None
    )
    assert any(
        item["external_actor_assessment"]["interaction_cycles"]
        for item in verbose_view["scenario_reports"]
        if item["external_actor_assessment"] is not None
    )
    assert any(item["actor_responses"] for item in risk_view["scenario_risk_reviews"])
    assert any(item["interaction_kinds"] for item in risk_view["scenario_risk_reviews"])
