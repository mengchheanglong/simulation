from simulation_layer.scoring.engine import BranchComparisonEngine
from simulation_layer.examples.fixtures import build_example_simulation_packet


def test_external_actor_preview_emits_assessment_when_enabled() -> None:
    packet = build_example_simulation_packet(include_external_actors=True)
    result = BranchComparisonEngine(enable_external_actor_preview=True).evaluate(packet)

    for scenario_result in result.scenario_results:
        assert scenario_result.external_actor_assessment is not None
        assert scenario_result.external_actor_assessment.primary_actors
        assert scenario_result.external_actor_assessment.actor_responses
        assert scenario_result.external_actor_assessment.relationship_graph.relationship_edges
        assert scenario_result.external_actor_assessment.relationship_graph.highest_centrality_actor_ids
        assert scenario_result.external_actor_assessment.relationship_graph.graph_notes
        assert scenario_result.external_actor_assessment.interaction_cycles
        assert scenario_result.external_actor_assessment.ecosystem_volatility >= 0.0
        assert scenario_result.external_actor_assessment.assessment_notes
        assert all(response.response_kind for response in scenario_result.external_actor_assessment.actor_responses)
        assert all(response.response_timing for response in scenario_result.external_actor_assessment.actor_responses)
        assert all(cycle.interaction_events for cycle in scenario_result.external_actor_assessment.interaction_cycles)


def test_external_actor_preview_is_disabled_by_default() -> None:
    packet = build_example_simulation_packet(include_external_actors=True)
    result = BranchComparisonEngine().evaluate(packet)

    assert all(item.external_actor_assessment is None for item in result.scenario_results)
