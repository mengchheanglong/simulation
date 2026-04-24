from pathlib import Path
import shutil
import subprocess
import sys

from tests._paths import PROJECT_ROOT

from simulation_layer.calibration.analysis import build_calibration_report
from simulation_layer.calibration import (
    build_pending_calibration_records,
    update_calibration_records,
)
from simulation_layer.scoring.engine import BranchComparisonEngine
from simulation_layer.examples.fixtures import (
    build_default_framework,
    build_example_calibration_report,
    build_example_external_actor_observed_outcomes,
    build_minimal_example_simulation_packet,
    build_example_observed_outcomes,
    build_example_simulation_packet,
)
from simulation_layer.outputs.run_history import load_run_lineage_index
import json
from simulation_layer.io.serde import load_calibration_records, load_simulation_packet, load_simulation_result


def test_branch_comparison_engine_emits_valid_result_packet() -> None:
    packet = build_example_simulation_packet()
    result = BranchComparisonEngine().evaluate(packet)

    result.validate_against_packet(packet)
    assert result.comparison.ranking[0] == result.comparison.favored_scenario_id
    assert len(result.scenario_results) == len(packet.scenarios)
    assert result.recommended_validation_step.name
    assert all(item.role_interaction.primary_roles for item in result.scenario_results)
    assert all(item.environment_assessment.primary_factors for item in result.scenario_results)
    assert result.confidence_band.low <= result.confidence_band.overall_confidence <= result.confidence_band.high
    assert result.source_packet_lineage_id == packet.lineage.lineage_id
    assert result.lineage.parent_lineage_id == packet.lineage.lineage_id


def test_every_scenario_result_scores_every_framework_criterion() -> None:
    packet = build_example_simulation_packet()
    result = BranchComparisonEngine().evaluate(packet)
    criterion_ids = {criterion.criterion_id for criterion in build_default_framework().criteria}

    for scenario_result in result.scenario_results:
        assert {score.criterion_id for score in scenario_result.scores} == criterion_ids


def test_pending_calibration_records_are_created_for_each_scenario() -> None:
    packet = build_example_simulation_packet()
    result = BranchComparisonEngine().evaluate(packet)
    records = build_pending_calibration_records(result)

    assert len(records) == len(packet.scenarios)
    assert all(record.outcome_status == "pending" for record in records)
    assert all(record.source_result_lineage_id == result.lineage.lineage_id for record in records)


def test_cli_writes_example_and_result_files() -> None:
    root = PROJECT_ROOT / ".tmp-test-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    input_path = root / "packet.json"
    output_dir = root / "out"

    write_example = subprocess.run(
        [sys.executable, "-m", "simulation_layer", "write-example", "--output", str(input_path)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert write_example.returncode == 0, write_example.stderr

    packet = load_simulation_packet(input_path)
    assert packet.simulation_id == "sim_branch_compare_001"

    run_cli = subprocess.run(
        [
            sys.executable,
            "-m",
            "simulation_layer",
            "run",
            "--input",
            str(input_path),
            "--output-dir",
            str(output_dir),
            "--with-calibration",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert run_cli.returncode == 0, run_cli.stderr

    try:
        result = load_simulation_result(output_dir / "simulation_result.json")
        result.validate_against_packet(packet)
        assert (output_dir / "operator_brief.json").exists()
        assert (output_dir / "operator_brief.md").exists()
        assert (output_dir / "agent_decision_contract.json").exists()
        assert (output_dir / "summary.json").exists()
        assert (output_dir / "compact_report.json").exists()
        assert (output_dir / "verbose_report.json").exists()
        assert (output_dir / "decision_summary.json").exists()
        assert (output_dir / "risk_review.json").exists()
        assert (output_dir / "run_lineage_index.json").exists()
        assert (output_dir / "mission_control_bundle.json").exists()
        assert (output_dir / "calibration_records.json").exists()
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_writes_example_packet_with_external_actors() -> None:
    root = PROJECT_ROOT / ".tmp-test-cli-external-actors"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    input_path = root / "packet.json"

    try:
        write_example = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "write-example",
                "--output",
                str(input_path),
                "--include-external-actors",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_example.returncode == 0, write_example.stderr

        packet = load_simulation_packet(input_path)
        assert packet.kernel_snapshot.external_actor_projections
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_writes_minimal_example_packet() -> None:
    root = PROJECT_ROOT / ".tmp-test-cli-minimal"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    input_path = root / "packet.json"

    try:
        write_example = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "write-example",
                "--output",
                str(input_path),
                "--mode",
                "minimal",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_example.returncode == 0, write_example.stderr

        packet = load_simulation_packet(input_path)
        expected = build_minimal_example_simulation_packet()
        assert packet.to_dict() == expected.to_dict()
        assert len(packet.scenarios) == 2
        assert packet.kernel_snapshot.role_projections == []
        assert packet.kernel_snapshot.environment_factors == []
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_calibration_updates_are_applied_deterministically() -> None:
    packet = build_example_simulation_packet()
    result = BranchComparisonEngine().evaluate(packet)
    pending_records = build_pending_calibration_records(result)
    observed_outcomes = build_example_observed_outcomes()

    updated_records = update_calibration_records(pending_records, observed_outcomes)
    updated_by_id = {record.scenario_id: record for record in updated_records}

    assert updated_by_id["scenario_mixed_mode"].outcome_status == "observed"
    assert updated_by_id["scenario_tool_first"].outcome_status == "invalidated"
    assert "Reduce confidence" in updated_by_id["scenario_tool_first"].confidence_adjustment_note
    assert updated_by_id["scenario_service_first"].actual_outcome_summary["realized_score"] == 4.4
    assert updated_by_id["scenario_service_first"].actual_outcome_summary["actor_response_signals"] == []


def test_external_actor_calibration_records_compare_predicted_responses() -> None:
    packet = build_example_simulation_packet(include_external_actors=True)
    result = BranchComparisonEngine(enable_external_actor_preview=True).evaluate(packet)
    pending_records = build_pending_calibration_records(result)
    observed_outcomes = build_example_external_actor_observed_outcomes()

    updated_records = update_calibration_records(pending_records, observed_outcomes)
    updated_by_id = {record.scenario_id: record for record in updated_records}

    mixed_mode = updated_by_id["scenario_mixed_mode"]
    tool_first = updated_by_id["scenario_tool_first"]
    assert mixed_mode.predicted_outcome_summary["actor_response_predictions"]
    assert any(
        "external actor responses" in note.lower() for note in mixed_mode.delta_notes
    )
    assert tool_first.actual_outcome_summary["actor_response_signals"]
    assert any(
        "external actor responses" in note.lower() for note in tool_first.delta_notes
    )


def test_cli_updates_calibration_files() -> None:
    root = PROJECT_ROOT / ".tmp-test-calibration-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    goldens_dir = root / "goldens"
    output_dir = root / "updated"

    try:
        write_goldens = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-goldens", "--output-dir", str(goldens_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_goldens.returncode == 0, write_goldens.stderr

        update_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "update-calibration",
                "--records",
                str(goldens_dir / "example_calibration_records.json"),
                "--observed-outcomes",
                str(goldens_dir / "example_observed_outcomes.json"),
                "--output-dir",
                str(output_dir),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert update_cli.returncode == 0, update_cli.stderr
        updated_records = load_calibration_records(output_dir / "updated_calibration_records.json")
        assert any(record.outcome_status == "invalidated" for record in updated_records)
        assert (output_dir / "calibration_summary.json").exists()
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_calibration_report_highlights_invalidated_patterns() -> None:
    report = build_example_calibration_report()

    assert report["observed_records"] == 3
    assert report["calibration_readiness"]["status"] == "needs_attention"
    assert report["metrics"]["invalidated_rate"] == 0.3333
    assert report["metrics"]["observed_actor_response_records"] == 0
    assert report["mismatch_breakdown"]["score_mismatch"]["worst_scenarios"]
    assert report["mismatch_breakdown"]["evidence_mismatch"]["worst_scenarios"]
    assert any(
        item["pattern"] == "sensitivity:high" for item in report["recurring_miss_patterns"]
    )
    assert any("invalidated scenarios" in recommendation.lower() or "invalidated" in recommendation.lower()
               for recommendation in report["recommendations"])


def test_external_actor_calibration_report_tracks_response_alignment() -> None:
    packet = build_example_simulation_packet(include_external_actors=True)
    result = BranchComparisonEngine(enable_external_actor_preview=True).evaluate(packet)
    pending_records = build_pending_calibration_records(result)
    updated_records = update_calibration_records(pending_records, build_example_external_actor_observed_outcomes())

    report = build_calibration_report(updated_records)

    assert report["metrics"]["observed_actor_response_records"] == 3
    assert report["metrics"]["actor_response_kind_match_rate"] > 0.0
    assert report["metrics"]["actor_response_timing_match_rate"] >= 0.0
    assert report["mismatch_breakdown"]["actor_response_mismatch"]["observed_records"] == 3
    assert any(
        item["pattern"].startswith("actor_response:") for item in report["recurring_miss_patterns"]
    )


def test_cli_reports_calibration_summary() -> None:
    root = PROJECT_ROOT / ".tmp-test-calibration-report-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    goldens_dir = root / "goldens"
    report_dir = root / "report"

    try:
        write_goldens = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-goldens", "--output-dir", str(goldens_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_goldens.returncode == 0, write_goldens.stderr

        report_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "report-calibration",
                "--records",
                str(goldens_dir / "example_updated_calibration_records.json"),
                "--output-dir",
                str(report_dir),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert report_cli.returncode == 0, report_cli.stderr
        assert (report_dir / "calibration_report.json").exists()
        assert (report_dir / "calibration_follow_up.json").exists()
        assert (report_dir / "report_summary.json").exists()
        summary = json.loads((report_dir / "report_summary.json").read_text(encoding="utf-8"))
        assert summary["readiness_status"] == "needs_attention"
        assert summary["observed_actor_response_records"] == 0
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_builds_calibration_history_view() -> None:
    root = PROJECT_ROOT / ".tmp-test-calibration-history-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    goldens_dir = root / "goldens"
    history_path = root / "history" / "calibration_history_view.json"

    try:
        write_goldens = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-goldens", "--output-dir", str(goldens_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_goldens.returncode == 0, write_goldens.stderr

        history_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "build-calibration-history",
                "--reports",
                str(goldens_dir / "example_calibration_report.json"),
                str(goldens_dir / "example_alternative_calibration_report.json"),
                "--output",
                str(history_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert history_cli.returncode == 0, history_cli.stderr
        history = json.loads(history_path.read_text(encoding="utf-8"))
        assert history["report_count"] == 2
        assert history["readiness_summary"]["latest_status"] == "watch"
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_builds_run_index_and_history_views() -> None:
    root = PROJECT_ROOT / ".tmp-test-history-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    goldens_dir = root / "goldens"
    index_dir = root / "indexes"
    history_path = root / "history" / "run_history_view.json"

    try:
        write_goldens = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-goldens", "--output-dir", str(goldens_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_goldens.returncode == 0, write_goldens.stderr

        index_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "index-run",
                "--packet",
                str(goldens_dir / "example_simulation_packet.json"),
                "--result",
                str(goldens_dir / "example_simulation_result.json"),
                "--calibration-records",
                str(goldens_dir / "example_updated_calibration_records.json"),
                "--calibration-report",
                str(goldens_dir / "example_calibration_report.json"),
                "--output",
                str(index_dir / "run_lineage_index.json"),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert index_cli.returncode == 0, index_cli.stderr

        run_index = load_run_lineage_index(index_dir / "run_lineage_index.json")
        assert run_index["simulation_id"] == "sim_branch_compare_001"

        history_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "build-history",
                "--indexes",
                str(index_dir / "run_lineage_index.json"),
                "--output",
                str(history_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert history_cli.returncode == 0, history_cli.stderr
        assert history_path.exists()
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_builds_mission_control_bundle_from_run_directory() -> None:
    root = PROJECT_ROOT / ".tmp-test-bundle-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    input_path = root / "packet.json"
    run_dir = root / "run"
    bundle_path = root / "bundle" / "mission_control_bundle.json"

    try:
        write_example = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-example", "--output", str(input_path)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_example.returncode == 0, write_example.stderr

        run_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "run",
                "--input",
                str(input_path),
                "--output-dir",
                str(run_dir),
                "--with-calibration",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert run_cli.returncode == 0, run_cli.stderr

        bundle_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "bundle-run",
                "--run-dir",
                str(run_dir),
                "--packet",
                str(input_path),
                "--output",
                str(bundle_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert bundle_cli.returncode == 0, bundle_cli.stderr

        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        assert bundle["simulation_id"] == "sim_branch_compare_001"
        assert bundle["artifact_inventory"]["has_run_lineage_index"] is True
        assert bundle["artifact_inventory"]["has_decision_summary"] is True
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_compares_mission_control_bundles() -> None:
    root = PROJECT_ROOT / ".tmp-test-bundle-comparison-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    goldens_dir = root / "goldens"
    comparison_path = root / "comparison" / "bundle_comparison.json"
    manifest_path = root / "comparison" / "bundle_comparison_manifest.json"

    try:
        write_goldens = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-goldens", "--output-dir", str(goldens_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_goldens.returncode == 0, write_goldens.stderr

        compare_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "compare-bundles",
                "--bundles",
                str(goldens_dir / "example_mission_control_bundle.json"),
                str(goldens_dir / "example_alternative_mission_control_bundle.json"),
                "--baseline-simulation-id",
                "sim_branch_compare_001",
                "--output",
                str(comparison_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert compare_cli.returncode == 0, compare_cli.stderr
        comparison = json.loads(comparison_path.read_text(encoding="utf-8"))
        assert comparison["bundle_count"] == 2
        assert comparison["favored_scenario_summary"]["changed"] is True
        assert comparison["assumption_delta_summary"]["latest_high_sensitivity_assumption_count"] == 6
        assert comparison["recommendation_delta_summary"]["changed"] is True
        assert comparison["risk_delta_summary"]["changed"] is True
        assert comparison["decision_anchor_delta_summary"]["changed"] is True
        assert comparison["missing_information_delta_summary"]["changed"] is True
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["comparison_summary"]["favored_path_changed"] is True
        assert manifest["comparison_summary"]["latest_external_actor_count"] == 3
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_builds_mission_control_history_view() -> None:
    root = PROJECT_ROOT / ".tmp-test-bundle-history-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    goldens_dir = root / "goldens"
    history_path = root / "history" / "mission_control_history_view.json"
    manifest_path = root / "history" / "bundle_history_manifest.json"

    try:
        write_goldens = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-goldens", "--output-dir", str(goldens_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_goldens.returncode == 0, write_goldens.stderr

        history_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "build-bundle-history",
                "--bundles",
                str(goldens_dir / "example_mission_control_bundle.json"),
                str(goldens_dir / "example_alternative_mission_control_bundle.json"),
                "--output",
                str(history_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert history_cli.returncode == 0, history_cli.stderr

        history = json.loads(history_path.read_text(encoding="utf-8"))
        assert history["bundle_count"] == 2
        assert history["external_actor_trend"]["runs_with_external_actor_assessment"] == 1
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["history_summary"]["latest_simulation_id"] == "sim_branch_compare_002"
        assert manifest["history_summary"]["runs_with_external_actor_assessment"] == 1
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_builds_decision_change_review() -> None:
    root = PROJECT_ROOT / ".tmp-test-decision-change-review-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    goldens_dir = root / "goldens"
    review_path = root / "review" / "decision_change_review.json"
    manifest_path = root / "review" / "decision_review_manifest.json"

    try:
        write_goldens = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-goldens", "--output-dir", str(goldens_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_goldens.returncode == 0, write_goldens.stderr

        review_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "review-decision-change",
                "--bundles",
                str(goldens_dir / "example_mission_control_bundle.json"),
                str(goldens_dir / "example_alternative_mission_control_bundle.json"),
                "--baseline-simulation-id",
                "sim_branch_compare_001",
                "--output",
                str(review_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert review_cli.returncode == 0, review_cli.stderr

        review = json.loads(review_path.read_text(encoding="utf-8"))
        assert review["favored_path_changed"] is True
        assert review["operator_posture"] == "reconsider_favored_path"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["review_summary"]["operator_posture"] == "reconsider_favored_path"
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_builds_decision_change_review_with_policy_config() -> None:
    root = PROJECT_ROOT / ".tmp-test-decision-change-review-policy-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    goldens_dir = root / "goldens"
    policy_path = root / "policy" / "decision_review_policy.json"
    review_path = root / "review" / "decision_change_review.json"
    manifest_path = root / "review" / "decision_review_manifest.json"

    try:
        write_goldens = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-goldens", "--output-dir", str(goldens_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_goldens.returncode == 0, write_goldens.stderr

        write_policy = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "write-decision-review-policy",
                "--output",
                str(policy_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_policy.returncode == 0, write_policy.stderr

        review_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "review-decision-change",
                "--bundles",
                str(goldens_dir / "example_mission_control_bundle.json"),
                str(goldens_dir / "example_alternative_mission_control_bundle.json"),
                "--baseline-simulation-id",
                "sim_branch_compare_001",
                "--policy-config",
                str(policy_path),
                "--output",
                str(review_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert review_cli.returncode == 0, review_cli.stderr

        review = json.loads(review_path.read_text(encoding="utf-8"))
        assert review["operator_posture"] == "reconsider_favored_path"
        assert review["policy_reference"]["source_kind"] == "file"
        assert review["policy_reference"]["source_ref"] == str(policy_path.resolve())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["inputs"]["policy_reference"]["source_ref"] == str(policy_path.resolve())
    finally:
        if root.exists():
            shutil.rmtree(root)
