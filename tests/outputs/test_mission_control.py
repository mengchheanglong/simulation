from pathlib import Path
import shutil

from tests._paths import PROJECT_ROOT

from simulation_layer.examples.fixtures import (
    build_example_bundle_comparison_manifest,
    build_example_bundle_history_manifest,
    build_example_alternative_mission_control_bundle,
    build_example_decision_change_review,
    build_example_decision_review_manifest,
    build_example_mission_control_bundle,
    build_example_mission_control_history_view,
)
from simulation_layer.outputs.decision_review_config import (
    build_default_decision_review_policy_config,
    decision_review_policy_from_dict,
    decision_review_policy_to_dict,
)
from simulation_layer.outputs.mission_control import (
    build_decision_change_review,
    build_mission_control_bundle_comparison,
    build_mission_control_bundle_from_run_directory,
)


def test_example_mission_control_bundle_contains_expected_views() -> None:
    bundle = build_example_mission_control_bundle()

    assert bundle["simulation_id"] == "sim_branch_compare_001"
    assert bundle["artifact_inventory"]["has_operator_brief"] is True
    assert bundle["primary_brief"]["brief"]["recommended_path"] == "scenario_mixed_mode"
    assert bundle["assumption_summary"]["high_sensitivity_assumption_count"] == 5
    assert bundle["external_actor_summary"]["unique_actor_count"] == 0
    assert bundle["external_actor_summary"]["favored_primary_response_kinds"] == []
    assert bundle["external_actor_summary"]["favored_relationship_edge_count"] == 0
    assert bundle["compact_report"]["favored_scenario_id"] == "scenario_mixed_mode"
    assert bundle["decision_summary"]["favored_scenario_id"] == "scenario_mixed_mode"
    assert bundle["risk_review"]["simulation_id"] == "sim_branch_compare_001"
    assert bundle["calibration_follow_up"] is not None
    assert bundle["run_lineage_index"]["simulation_id"] == "sim_branch_compare_001"


def test_bundle_from_run_directory_uses_existing_outputs() -> None:
    root = PROJECT_ROOT / ".tmp-test-mission-control"
    goldens = PROJECT_ROOT / "artifacts" / "goldens"
    if root.exists():
        shutil.rmtree(root)
    run_dir = root / "run"
    run_dir.mkdir(parents=True)

    try:
        bundle = build_example_mission_control_bundle()
        copies = {
            "simulation_result.json": "example_simulation_result.json",
            "compact_report.json": "example_compact_result_report.json",
            "decision_summary.json": "example_decision_summary_view.json",
            "risk_review.json": "example_risk_review_view.json",
            "run_lineage_index.json": "example_run_lineage_index.json",
            "calibration_records.json": "example_calibration_records.json",
        }
        for target_name, source_name in copies.items():
            (run_dir / target_name).write_text(
                (goldens / source_name).read_text(encoding="utf-8"),
                encoding="utf-8",
            )

        rebuilt = build_mission_control_bundle_from_run_directory(
            run_dir,
            packet_path=goldens / "example_simulation_packet.json",
        )

        assert rebuilt["simulation_id"] == bundle["simulation_id"]
        assert rebuilt["artifact_inventory"]["has_operator_brief"] is False
        assert rebuilt["artifact_inventory"]["has_compact_report"] is True
        assert rebuilt["artifact_inventory"]["has_calibration_records"] is True
        assert rebuilt["primary_brief"]["brief"]["recommended_path"] == "scenario_mixed_mode"
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_bundle_comparison_surfaces_cross_run_deltas() -> None:
    baseline = build_example_mission_control_bundle()
    alternative = build_example_alternative_mission_control_bundle()

    comparison = build_mission_control_bundle_comparison(
        [alternative, baseline],
        baseline_simulation_id="sim_branch_compare_001",
        generated_at="2026-05-20T11:05:00+07:00",
    )

    assert comparison["bundle_count"] == 2
    assert comparison["baseline_simulation_id"] == "sim_branch_compare_001"
    assert comparison["baseline_primary_brief"]["brief"]["recommended_path"] == "scenario_mixed_mode"
    assert comparison["latest_primary_brief"]["brief"]["recommended_path"] == "scenario_service_first"
    assert comparison["favored_scenario_summary"]["changed"] is True
    assert comparison["confidence_summary"]["delta_latest_vs_baseline"] == 0.1272
    assert comparison["assumption_delta_summary"]["baseline_high_sensitivity_assumption_count"] == 5
    assert comparison["assumption_delta_summary"]["latest_high_sensitivity_assumption_count"] == 6
    assert len(comparison["assumption_delta_summary"]["added_high_sensitivity_assumptions"]) == 1
    assert len(comparison["assumption_delta_summary"]["confidence_shifts"]) == 2
    assert comparison["recommendation_delta_summary"]["changed"] is True
    assert comparison["recommendation_delta_summary"]["change_axes"] == [
        "name",
        "description",
        "why_this_next",
    ]
    assert comparison["risk_delta_summary"]["changed"] is True
    assert comparison["risk_delta_summary"]["latest_highest_risk_scenario_id"] == "scenario_tool_first"
    assert len(comparison["risk_delta_summary"]["added_global_watchpoints"]) == 2
    assert comparison["decision_anchor_delta_summary"]["changed"] is True
    assert comparison["decision_anchor_delta_summary"]["strongest_criterion_changed"] is False
    assert comparison["decision_anchor_delta_summary"]["watch_criterion_changed"] is True
    assert comparison["decision_anchor_delta_summary"]["latest_strongest_criterion"]["criterion_id"] == "learning_value"
    assert comparison["missing_information_delta_summary"]["changed"] is True
    assert comparison["missing_information_delta_summary"]["baseline_missing_information_count"] == 4
    assert comparison["missing_information_delta_summary"]["latest_missing_information_count"] == 3
    assert len(comparison["missing_information_delta_summary"]["added_missing_information"]) == 1
    assert len(comparison["missing_information_delta_summary"]["removed_missing_information"]) == 2
    assert comparison["external_actor_delta_summary"]["changed"] is True
    assert comparison["external_actor_delta_summary"]["baseline_unique_actor_count"] == 0
    assert comparison["external_actor_delta_summary"]["latest_unique_actor_count"] == 3
    assert len(comparison["external_actor_delta_summary"]["added_actor_ids"]) == 3
    assert "favored_ecosystem_volatility_delta" in comparison["external_actor_delta_summary"]
    assert comparison["bundle_deltas"][1]["external_actor_count"] == 3
    assert comparison["bundle_deltas"][1]["simulation_id"] == "sim_branch_compare_002"
    assert alternative["external_actor_summary"]["favored_primary_response_kinds"]
    assert alternative["external_actor_summary"]["favored_relationship_edge_count"] == 2


def test_mission_control_history_view_surfaces_actor_and_assumption_trends() -> None:
    history = build_example_mission_control_history_view()

    assert history["bundle_count"] == 2
    assert history["simulation_ids"] == ["sim_branch_compare_001", "sim_branch_compare_002"]
    assert history["latest_primary_brief"]["brief"]["recommended_path"] == "scenario_service_first"
    assert history["assumption_trend"]["high_sensitivity_count_summary"]["latest"] == 6
    assert history["external_actor_trend"]["runs_with_external_actor_assessment"] == 1
    assert len(history["external_actor_trend"]["unique_actor_ids"]) == 3
    assert history["external_actor_trend"]["relationship_edge_count_summary"]["latest"] == 2.0
    assert "ecosystem_volatility_summary" in history["external_actor_trend"]
    assert history["latest_decision_snapshot"]["simulation_id"] == "sim_branch_compare_002"


def test_decision_change_review_prioritizes_material_operator_changes() -> None:
    review = build_example_decision_change_review()

    assert review["baseline_simulation_id"] == "sim_branch_compare_001"
    assert review["latest_simulation_id"] == "sim_branch_compare_002"
    assert review["policy_reference"]["policy_id"] == "decision_review_policy_default"
    assert review["policy_reference"]["policy_version"] == "sim.v0.decision_review_policy.1"
    assert review["policy_reference"]["source_kind"] == "embedded_default"
    assert review["policy_reference"]["source_ref"] is None
    assert review["favored_path_changed"] is True
    assert review["baseline_primary_brief"]["brief"]["recommended_path"] == "scenario_mixed_mode"
    assert review["latest_primary_brief"]["brief"]["recommended_path"] == "scenario_service_first"
    assert review["overall_change_severity"] == "high"
    assert review["operator_posture"] == "reconsider_favored_path"
    assert "favored_path" in review["changed_categories"]
    assert "recommendation" in review["review_focus"]


def test_decision_change_review_uses_injected_policy_config() -> None:
    baseline = build_example_mission_control_bundle()
    alternative = build_example_alternative_mission_control_bundle()
    custom_policy_data = decision_review_policy_to_dict(build_default_decision_review_policy_config())
    custom_policy_data["posture"]["favored_path_changed"] = "watch_closely"
    custom_policy = decision_review_policy_from_dict(custom_policy_data)

    review = build_decision_change_review(
        [baseline, alternative],
        baseline_simulation_id="sim_branch_compare_001",
        config=custom_policy,
        policy_source_kind="file",
        policy_source_ref="configs/custom_policy.json",
    )

    assert review["favored_path_changed"] is True
    assert review["policy_reference"]["policy_id"] == "decision_review_policy_default"
    assert review["policy_reference"]["source_kind"] == "file"
    assert review["policy_reference"]["source_ref"] == "configs/custom_policy.json"
    assert review["operator_posture"] == "watch_closely"


def test_decision_review_manifest_traces_inputs_outputs_and_policy() -> None:
    manifest = build_example_decision_review_manifest()

    assert manifest["inputs"]["bundle_count"] == 2
    assert manifest["inputs"]["baseline_simulation_id"] == "sim_branch_compare_001"
    assert manifest["inputs"]["policy_reference"]["policy_id"] == "decision_review_policy_default"
    assert manifest["review_summary"]["operator_posture"] == "reconsider_favored_path"
    assert manifest["outputs"]["decision_change_review_path"].startswith("artifacts/goldens/")
    assert manifest["outputs"]["decision_change_review_path"].endswith("example_decision_change_review.json")


def test_bundle_comparison_manifest_traces_inputs_outputs_and_summary() -> None:
    manifest = build_example_bundle_comparison_manifest()

    assert manifest["inputs"]["bundle_count"] == 2
    assert manifest["inputs"]["baseline_simulation_id"] == "sim_branch_compare_001"
    assert manifest["comparison_summary"]["favored_path_changed"] is True
    assert "external_actors" in manifest["comparison_summary"]["changed_sections"]
    assert manifest["outputs"]["mission_control_bundle_comparison_path"].startswith("artifacts/goldens/")
    assert manifest["outputs"]["mission_control_bundle_comparison_path"].endswith(
        "example_mission_control_bundle_comparison.json"
    )


def test_bundle_history_manifest_traces_inputs_outputs_and_summary() -> None:
    manifest = build_example_bundle_history_manifest()

    assert manifest["inputs"]["bundle_count"] == 2
    assert manifest["history_summary"]["latest_simulation_id"] == "sim_branch_compare_002"
    assert manifest["history_summary"]["runs_with_external_actor_assessment"] == 1
    assert "external_actors" in manifest["history_summary"]["top_trend_sections"]
    assert manifest["outputs"]["mission_control_history_view_path"].startswith("artifacts/goldens/")
    assert manifest["outputs"]["mission_control_history_view_path"].endswith(
        "example_mission_control_history_view.json"
    )
