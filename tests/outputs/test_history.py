from copy import deepcopy

from simulation_layer.calibration.analysis import build_calibration_history_view, build_calibration_report
from simulation_layer.scoring.engine import BranchComparisonEngine
from simulation_layer.examples.fixtures import (
    EXAMPLE_HISTORY_GENERATED_AT,
    build_example_calibration_history_view,
    build_example_simulation_packet,
    build_example_simulation_result,
    update_example_calibration_records,
)
from simulation_layer.outputs.run_history import build_run_history_view, build_run_lineage_index


def test_run_lineage_index_links_packet_result_and_calibration() -> None:
    packet = build_example_simulation_packet()
    result = build_example_simulation_result()
    records = update_example_calibration_records()
    report = build_calibration_report(records)

    index = build_run_lineage_index(
        packet,
        result,
        calibration_records=records,
        calibration_report=report,
    )

    assert index["lineage_chain"]["packet_lineage_id"] == packet.lineage.lineage_id
    assert index["lineage_chain"]["result_lineage_id"] == result.lineage.lineage_id
    assert index["lineage_chain"]["calibration_report_lineage_id"] == report["lineage"]["lineage_id"]
    assert index["result_artifact"]["source_packet_lineage_id"] == packet.lineage.lineage_id
    assert index["calibration_artifacts"]["record_count"] == len(records)
    assert index["calibration_artifacts"]["observed_records"] == len(records)
    assert index["external_actor_summary"]["unique_actor_count"] == 0
    assert index["scenario_ranking"] == list(result.comparison.ranking)


def test_run_history_view_summarizes_multiple_runs() -> None:
    packet = build_example_simulation_packet()
    result = build_example_simulation_result()
    records = update_example_calibration_records()
    index_one = build_run_lineage_index(packet, result, calibration_records=records)

    index_two = deepcopy(index_one)
    index_two["simulation_id"] = "sim_branch_compare_002"
    index_two["packet_artifact"]["created_at"] = "2026-04-22T09:45:00+07:00"
    index_two["packet_artifact"]["lineage_id"] = "lineage.packet.sim_branch_compare_002"
    index_two["result_artifact"]["evaluated_at"] = "2026-04-22T10:00:00+07:00"
    index_two["result_artifact"]["favored_scenario_id"] = "scenario_service_first"
    index_two["result_artifact"]["overall_confidence"] = 0.6111
    index_two["result_artifact"]["confidence_label"] = "medium"
    index_two["result_artifact"]["lineage_id"] = "lineage.packet.sim_branch_compare_002.result"
    index_two["result_artifact"]["parent_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    index_two["result_artifact"]["source_packet_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    index_two["calibration_artifacts"]["observed_records"] = 1
    index_two["calibration_artifacts"]["status_counts"] = {"pending": 2, "observed": 1}
    index_two["lineage_chain"]["packet_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    index_two["lineage_chain"]["result_lineage_id"] = "lineage.packet.sim_branch_compare_002.result"
    index_two["lineage_chain"]["calibration_report_lineage_id"] = None

    history = build_run_history_view(
        [index_two, index_one],
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
    )

    assert history["total_runs"] == 2
    assert history["simulation_ids"] == ["sim_branch_compare_001", "sim_branch_compare_002"]
    assert history["confidence_summary"]["latest"] == 0.6111
    assert history["calibration_summary"]["runs_with_records"] == 2
    assert history["calibration_summary"]["total_observed_records"] == 4
    assert history["favored_scenario_trend"][0]["count"] == 1
    assert history["external_actor_trend"]["runs_with_external_actor_assessment"] == 0
    assert history["run_summaries"][1]["favored_scenario_id"] == "scenario_service_first"


def test_run_history_view_summarizes_external_actor_trends() -> None:
    base_packet = build_example_simulation_packet()
    base_result = build_example_simulation_result()
    base_index = build_run_lineage_index(base_packet, base_result)

    actor_packet = build_example_simulation_packet(include_external_actors=True)
    actor_result = BranchComparisonEngine(enable_external_actor_preview=True).evaluate(actor_packet)
    actor_index = build_run_lineage_index(actor_packet, actor_result)
    actor_index["simulation_id"] = "sim_branch_compare_002"
    actor_index["packet_artifact"]["created_at"] = "2026-04-22T09:45:00+07:00"
    actor_index["packet_artifact"]["lineage_id"] = "lineage.packet.sim_branch_compare_002"
    actor_index["result_artifact"]["evaluated_at"] = "2026-04-22T10:00:00+07:00"
    actor_index["result_artifact"]["lineage_id"] = "lineage.packet.sim_branch_compare_002.result"
    actor_index["result_artifact"]["parent_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    actor_index["result_artifact"]["source_packet_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    actor_index["lineage_chain"]["packet_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    actor_index["lineage_chain"]["result_lineage_id"] = "lineage.packet.sim_branch_compare_002.result"

    history = build_run_history_view(
        [base_index, actor_index],
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
    )

    assert history["external_actor_trend"]["runs_with_external_actor_assessment"] == 1
    assert len(history["external_actor_trend"]["unique_actor_ids"]) == 3
    assert history["external_actor_trend"]["latest_favored_actor_ids"]
    assert history["external_actor_trend"]["competition_pressure_summary"]["latest"] is not None
    assert history["external_actor_trend"]["ecosystem_volatility_summary"]["latest"] is not None
    assert history["run_summaries"][1]["external_actor_count"] == 3
    assert history["run_summaries"][1]["favored_primary_actor_ids"]


def test_calibration_history_view_summarizes_learning_trends() -> None:
    history = build_example_calibration_history_view()

    assert history["report_count"] == 2
    assert history["simulation_ids"] == ["sim_branch_compare_001", "sim_branch_compare_002"]
    assert history["readiness_summary"]["latest_status"] == "watch"
    assert history["readiness_summary"]["status_changed"] is True
    assert history["metric_trends"]["mean_absolute_score_error_summary"]["direction"] == "increasing"
    assert history["learning_priorities"]
    assert history["report_summaries"][1]["top_recurring_pattern"] == "type:market"


def test_calibration_history_view_requires_reports() -> None:
    try:
        build_calibration_history_view([])
    except ValueError as exc:
        assert "requires at least one report" in str(exc)
    else:
        raise AssertionError("Expected build_calibration_history_view to reject empty input")
