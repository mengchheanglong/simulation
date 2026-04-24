import json
from pathlib import Path
import shutil
import subprocess
import sys

from tests._paths import PROJECT_ROOT

from simulation_layer.calibration import build_pending_calibration_records
from simulation_layer.examples.fixtures import (
    build_example_alternative_calibration_report,
    build_example_bundle_comparison_manifest,
    build_example_bundle_history_manifest,
    build_example_alternative_mission_control_bundle,
    build_example_agent_decision_contract,
    build_example_calibration_history_view,
    build_example_calibration_follow_up_view,
    build_example_calibration_report,
    build_example_calibration_pilot_scorecard,
    build_example_counterfactual_replay_corpus,
    build_example_decision_change_review,
    build_example_decision_review_manifest,
    build_example_decision_summary_view,
    build_example_mission_control_bundle_comparison,
    build_example_mission_control_bundle,
    build_example_mission_control_history_view,
    build_minimal_example_simulation_packet,
    build_example_operator_brief,
    build_example_observed_outcomes,
    build_example_run_history_view,
    build_example_run_lineage_index,
    build_example_risk_review_view,
    build_example_simulation_packet,
    build_example_simulation_result,
    update_example_calibration_records,
)
from simulation_layer.io.json_schema import build_schema_artifacts
from simulation_layer.outputs.reports import (
    build_agent_decision_contract,
    build_compact_result_report,
    build_operator_brief,
    build_verbose_result_report,
)
from simulation_layer.io.serde import (
    load_calibration_records,
    load_observed_outcomes,
    load_simulation_packet,
    load_simulation_result,
)
from simulation_layer.outputs.decision_review_config import (
    build_default_decision_review_policy_config,
    decision_review_policy_to_dict,
    load_decision_review_policy,
)
from simulation_layer.scoring.config import load_scoring_config, scoring_config_to_dict, build_default_branch_scoring_config


def test_schema_artifacts_cover_v0_constraints() -> None:
    schemas = build_schema_artifacts()

    packet_schema = schemas["simulation_packet.schema.json"]
    result_schema = schemas["simulation_result.schema.json"]
    calibration_schema = schemas["calibration_record.schema.json"]
    observed_outcome_schema = schemas["observed_outcome.schema.json"]
    report_schema = schemas["calibration_report.schema.json"]
    calibration_history_schema = schemas["calibration_history_view.schema.json"]
    calibration_pilot_scorecard_schema = schemas["calibration_pilot_scorecard.schema.json"]
    counterfactual_replay_schema = schemas["counterfactual_replay_corpus.schema.json"]
    compact_report_schema = schemas["compact_result_report.schema.json"]
    agent_decision_contract_schema = schemas["agent_decision_contract.schema.json"]
    operator_brief_schema = schemas["operator_brief.schema.json"]
    verbose_report_schema = schemas["verbose_result_report.schema.json"]
    decision_summary_schema = schemas["decision_summary_view.schema.json"]
    risk_review_schema = schemas["risk_review_view.schema.json"]
    calibration_follow_up_schema = schemas["calibration_follow_up_view.schema.json"]
    run_lineage_index_schema = schemas["run_lineage_index.schema.json"]
    run_history_view_schema = schemas["run_history_view.schema.json"]
    mission_control_bundle_schema = schemas["mission_control_bundle.schema.json"]
    mission_control_history_view_schema = schemas["mission_control_history_view.schema.json"]
    decision_change_review_schema = schemas["decision_change_review.schema.json"]
    decision_review_manifest_schema = schemas["decision_review_manifest.schema.json"]
    bundle_comparison_manifest_schema = schemas["bundle_comparison_manifest.schema.json"]
    bundle_history_manifest_schema = schemas["bundle_history_manifest.schema.json"]
    mission_control_bundle_comparison_schema = schemas["mission_control_bundle_comparison.schema.json"]

    assert packet_schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert packet_schema["properties"]["scenarios"]["minItems"] == 2
    assert packet_schema["properties"]["scenarios"]["maxItems"] == 5
    assert "schema_version" in packet_schema["required"]
    assert "role_projections" in packet_schema["$defs"]["KernelSnapshotPacket"]["properties"]
    assert "environment_factors" in packet_schema["$defs"]["KernelSnapshotPacket"]["properties"]
    assert "external_actor_projections" in packet_schema["$defs"]["KernelSnapshotPacket"]["properties"]
    assert "simulator_version" in result_schema["required"]
    assert "role_interaction" in result_schema["$defs"]["ScenarioResult"]["properties"]
    assert "environment_assessment" in result_schema["$defs"]["ScenarioResult"]["properties"]
    assert "external_actor_assessment" in result_schema["$defs"]["ScenarioResult"]["properties"]
    assert "actor_responses" in result_schema["$defs"]["ExternalActorAssessment"]["properties"]
    assert "interaction_cycles" in result_schema["$defs"]["ExternalActorAssessment"]["properties"]
    assert "phase_adaptation_status" in result_schema["$defs"]["ShadowExecutionStep"]["properties"]
    assert "branch_selected_adjustment" in result_schema["$defs"]["ShadowExecutionStep"]["properties"]
    assert "BranchSelectedPhaseAdjustment" in result_schema["$defs"]
    assert calibration_schema["properties"]["outcome_status"]["enum"] == [
        "pending",
        "observed",
        "partial",
        "invalidated",
    ]
    assert observed_outcome_schema["properties"]["outcome_status"]["enum"] == [
        "observed",
        "partial",
        "invalidated",
    ]
    assert "actor_response_signals" in observed_outcome_schema["required"]
    assert "scenario_scoreboard" in compact_report_schema["required"]
    assert "decision" in agent_decision_contract_schema["required"]
    assert "recommended_next_action" in agent_decision_contract_schema["required"]
    assert "brief" in operator_brief_schema["required"]
    assert "top_decision_assumptions" in operator_brief_schema["properties"]["brief"]["required"]
    assert "primary_actor_response_kinds" in compact_report_schema["properties"]["scenario_scoreboard"]["items"]["required"]
    assert "ecosystem_volatility" in compact_report_schema["properties"]["scenario_scoreboard"]["items"]["required"]
    assert "scenario_reports" in verbose_report_schema["required"]
    assert "shadow_execution_trace" in verbose_report_schema["properties"]["scenario_reports"]["items"]["required"]
    assert "decision_summary" in decision_summary_schema["required"]
    assert "phase_adaptation_overview" in decision_summary_schema["required"]
    assert "branch_watchpoints" in decision_summary_schema["required"]
    assert "scenario_risk_reviews" in risk_review_schema["required"]
    assert "calibration_health" in calibration_follow_up_schema["required"]
    assert "lineage_chain" in run_lineage_index_schema["required"]
    assert "external_actor_summary" in run_lineage_index_schema["required"]
    assert "run_summaries" in run_history_view_schema["required"]
    assert "external_actor_trend" in run_history_view_schema["required"]
    assert "artifact_inventory" in mission_control_bundle_schema["required"]
    assert "primary_brief" in mission_control_bundle_schema["required"]
    assert "external_actor_trend" in mission_control_history_view_schema["required"]
    assert "latest_primary_brief" in mission_control_history_view_schema["required"]
    assert "operator_posture" in decision_change_review_schema["required"]
    assert "latest_primary_brief" in decision_change_review_schema["required"]
    assert "review_summary" in decision_review_manifest_schema["required"]
    assert "comparison_summary" in bundle_comparison_manifest_schema["required"]
    assert "history_summary" in bundle_history_manifest_schema["required"]
    assert "assumption_summary" in mission_control_bundle_schema["required"]
    assert "external_actor_summary" in mission_control_bundle_schema["required"]
    assert "baseline_primary_brief" in mission_control_bundle_comparison_schema["required"]
    assert "latest_primary_brief" in mission_control_bundle_comparison_schema["required"]
    assert "bundle_deltas" in mission_control_bundle_comparison_schema["required"]
    assert "assumption_delta_summary" in mission_control_bundle_comparison_schema["required"]
    assert "recommendation_delta_summary" in mission_control_bundle_comparison_schema["required"]
    assert "risk_delta_summary" in mission_control_bundle_comparison_schema["required"]
    assert "decision_anchor_delta_summary" in mission_control_bundle_comparison_schema["required"]
    assert "missing_information_delta_summary" in mission_control_bundle_comparison_schema["required"]
    assert "external_actor_delta_summary" in mission_control_bundle_comparison_schema["required"]
    assert "metrics" in report_schema["required"]
    assert "calibration_readiness" in report_schema["required"]
    assert "pilot_targets" in calibration_pilot_scorecard_schema["required"]
    assert "recommended_next_bottleneck" in calibration_pilot_scorecard_schema["required"]
    assert "mismatch_breakdown" in report_schema["required"]
    assert "readiness_summary" in calibration_history_schema["required"]
    assert "metric_trends" in calibration_history_schema["required"]
    assert "replay_cases" in counterfactual_replay_schema["required"]
    assert "recurring_miss_patterns" in report_schema["required"]
    assert "actor_response_kind_match_rate" in report_schema["properties"]["metrics"]["required"]
    assert "actor_response_health" in calibration_follow_up_schema["required"]
    assert "calibration_readiness" in calibration_follow_up_schema["required"]
    assert "mismatch_breakdown" in calibration_follow_up_schema["required"]


def test_cli_writes_schema_and_golden_artifacts() -> None:
    root = PROJECT_ROOT / ".tmp-test-artifacts"
    if root.exists():
        shutil.rmtree(root)
    schema_dir = root / "schemas"
    golden_dir = root / "goldens"

    try:
        write_schemas = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-schemas", "--output-dir", str(schema_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_schemas.returncode == 0, write_schemas.stderr

        write_goldens = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-goldens", "--output-dir", str(golden_dir)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_goldens.returncode == 0, write_goldens.stderr

        assert (schema_dir / "simulation_packet.schema.json").exists()
        assert (schema_dir / "simulation_result.schema.json").exists()
        assert (schema_dir / "compact_result_report.schema.json").exists()
        assert (schema_dir / "agent_decision_contract.schema.json").exists()
        assert (schema_dir / "operator_brief.schema.json").exists()
        assert (schema_dir / "verbose_result_report.schema.json").exists()
        assert (schema_dir / "decision_summary_view.schema.json").exists()
        assert (schema_dir / "risk_review_view.schema.json").exists()
        assert (schema_dir / "calibration_follow_up_view.schema.json").exists()
        assert (schema_dir / "run_lineage_index.schema.json").exists()
        assert (schema_dir / "run_history_view.schema.json").exists()
        assert (schema_dir / "mission_control_bundle.schema.json").exists()
        assert (schema_dir / "mission_control_history_view.schema.json").exists()
        assert (schema_dir / "decision_change_review.schema.json").exists()
        assert (schema_dir / "decision_review_manifest.schema.json").exists()
        assert (schema_dir / "bundle_comparison_manifest.schema.json").exists()
        assert (schema_dir / "bundle_history_manifest.schema.json").exists()
        assert (schema_dir / "mission_control_bundle_comparison.schema.json").exists()
        assert (schema_dir / "calibration_record.schema.json").exists()
        assert (schema_dir / "observed_outcome.schema.json").exists()
        assert (schema_dir / "calibration_report.schema.json").exists()
        assert (schema_dir / "calibration_history_view.schema.json").exists()
        assert (schema_dir / "calibration_pilot_scorecard.schema.json").exists()
        assert (schema_dir / "counterfactual_replay_corpus.schema.json").exists()
        assert (golden_dir / "example_simulation_packet.json").exists()
        assert (golden_dir / "example_minimal_simulation_packet.json").exists()
        assert (golden_dir / "example_simulation_result.json").exists()
        assert (golden_dir / "example_compact_result_report.json").exists()
        assert (golden_dir / "example_agent_decision_contract.json").exists()
        assert (golden_dir / "example_operator_brief.json").exists()
        assert (golden_dir / "example_operator_brief.md").exists()
        assert (golden_dir / "example_verbose_result_report.json").exists()
        assert (golden_dir / "example_decision_summary_view.json").exists()
        assert (golden_dir / "example_risk_review_view.json").exists()
        assert (golden_dir / "example_calibration_follow_up_view.json").exists()
        assert (golden_dir / "example_run_lineage_index.json").exists()
        assert (golden_dir / "example_run_history_view.json").exists()
        assert (golden_dir / "example_mission_control_bundle.json").exists()
        assert (golden_dir / "example_alternative_mission_control_bundle.json").exists()
        assert (golden_dir / "example_mission_control_history_view.json").exists()
        assert (golden_dir / "example_decision_change_review.json").exists()
        assert (golden_dir / "example_decision_review_manifest.json").exists()
        assert (golden_dir / "example_bundle_comparison_manifest.json").exists()
        assert (golden_dir / "example_bundle_history_manifest.json").exists()
        assert (golden_dir / "example_mission_control_bundle_comparison.json").exists()
        assert (golden_dir / "example_calibration_records.json").exists()
        assert (golden_dir / "example_observed_outcomes.json").exists()
        assert (golden_dir / "example_updated_calibration_records.json").exists()
        assert (golden_dir / "example_calibration_report.json").exists()
        assert (golden_dir / "example_alternative_calibration_report.json").exists()
        assert (golden_dir / "example_calibration_history_view.json").exists()
        assert (golden_dir / "example_calibration_pilot_scorecard.json").exists()
        assert (golden_dir / "example_counterfactual_replay_corpus.json").exists()
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_checked_in_golden_fixtures_validate() -> None:
    root = PROJECT_ROOT
    packet_path = root / "artifacts" / "goldens" / "example_simulation_packet.json"
    minimal_packet_path = root / "artifacts" / "goldens" / "example_minimal_simulation_packet.json"
    result_path = root / "artifacts" / "goldens" / "example_simulation_result.json"
    calibration_path = root / "artifacts" / "goldens" / "example_calibration_records.json"
    observed_path = root / "artifacts" / "goldens" / "example_observed_outcomes.json"
    updated_path = root / "artifacts" / "goldens" / "example_updated_calibration_records.json"
    report_path = root / "artifacts" / "goldens" / "example_calibration_report.json"
    alternative_report_path = root / "artifacts" / "goldens" / "example_alternative_calibration_report.json"
    calibration_history_path = root / "artifacts" / "goldens" / "example_calibration_history_view.json"
    calibration_pilot_scorecard_path = root / "artifacts" / "goldens" / "example_calibration_pilot_scorecard.json"
    counterfactual_replay_path = root / "artifacts" / "goldens" / "example_counterfactual_replay_corpus.json"
    compact_report_path = root / "artifacts" / "goldens" / "example_compact_result_report.json"
    agent_decision_contract_path = root / "artifacts" / "goldens" / "example_agent_decision_contract.json"
    operator_brief_path = root / "artifacts" / "goldens" / "example_operator_brief.json"
    verbose_report_path = root / "artifacts" / "goldens" / "example_verbose_result_report.json"
    decision_summary_path = root / "artifacts" / "goldens" / "example_decision_summary_view.json"
    risk_review_path = root / "artifacts" / "goldens" / "example_risk_review_view.json"
    calibration_follow_up_path = root / "artifacts" / "goldens" / "example_calibration_follow_up_view.json"
    run_lineage_index_path = root / "artifacts" / "goldens" / "example_run_lineage_index.json"
    run_history_view_path = root / "artifacts" / "goldens" / "example_run_history_view.json"
    mission_control_bundle_path = root / "artifacts" / "goldens" / "example_mission_control_bundle.json"
    alternative_mission_control_bundle_path = root / "artifacts" / "goldens" / "example_alternative_mission_control_bundle.json"
    mission_control_history_view_path = root / "artifacts" / "goldens" / "example_mission_control_history_view.json"
    decision_change_review_path = root / "artifacts" / "goldens" / "example_decision_change_review.json"
    decision_review_manifest_path = root / "artifacts" / "goldens" / "example_decision_review_manifest.json"
    bundle_comparison_manifest_path = root / "artifacts" / "goldens" / "example_bundle_comparison_manifest.json"
    bundle_history_manifest_path = root / "artifacts" / "goldens" / "example_bundle_history_manifest.json"
    mission_control_bundle_comparison_path = root / "artifacts" / "goldens" / "example_mission_control_bundle_comparison.json"

    packet = load_simulation_packet(packet_path)
    minimal_packet = load_simulation_packet(minimal_packet_path)
    result = load_simulation_result(result_path)
    calibration_records = load_calibration_records(calibration_path)
    observed_outcomes = load_observed_outcomes(observed_path)
    updated_records = load_calibration_records(updated_path)

    packet.validate()
    minimal_packet.validate()
    result.validate_against_packet(packet)
    expected_records = build_pending_calibration_records(result)
    expected_updated_records = update_example_calibration_records()
    expected_report = build_example_calibration_report()
    expected_alternative_report = build_example_alternative_calibration_report()
    expected_calibration_history = build_example_calibration_history_view()
    expected_calibration_pilot_scorecard = build_example_calibration_pilot_scorecard()
    expected_counterfactual_replay = build_example_counterfactual_replay_corpus()
    expected_compact_report = build_compact_result_report(result)
    expected_agent_decision_contract = build_agent_decision_contract(packet, result)
    expected_operator_brief = build_operator_brief(packet, result)
    expected_verbose_report = build_verbose_result_report(result)
    expected_decision_summary = build_example_decision_summary_view()
    expected_risk_review = build_example_risk_review_view()
    expected_calibration_follow_up = build_example_calibration_follow_up_view()
    expected_run_lineage_index = build_example_run_lineage_index()
    expected_run_history_view = build_example_run_history_view()
    expected_mission_control_bundle = build_example_mission_control_bundle()
    expected_alternative_mission_control_bundle = build_example_alternative_mission_control_bundle()
    expected_mission_control_history_view = build_example_mission_control_history_view()
    expected_decision_change_review = build_example_decision_change_review()
    expected_decision_review_manifest = build_example_decision_review_manifest()
    expected_bundle_comparison_manifest = build_example_bundle_comparison_manifest()
    expected_bundle_history_manifest = build_example_bundle_history_manifest()
    expected_mission_control_bundle_comparison = build_example_mission_control_bundle_comparison()
    checked_in_report = json.loads(report_path.read_text(encoding="utf-8"))
    checked_in_alternative_report = json.loads(alternative_report_path.read_text(encoding="utf-8"))
    checked_in_calibration_history = json.loads(calibration_history_path.read_text(encoding="utf-8"))
    checked_in_calibration_pilot_scorecard = json.loads(
        calibration_pilot_scorecard_path.read_text(encoding="utf-8")
    )
    checked_in_counterfactual_replay = json.loads(counterfactual_replay_path.read_text(encoding="utf-8"))
    checked_in_compact_report = json.loads(compact_report_path.read_text(encoding="utf-8"))
    checked_in_agent_decision_contract = json.loads(agent_decision_contract_path.read_text(encoding="utf-8"))
    checked_in_operator_brief = json.loads(operator_brief_path.read_text(encoding="utf-8"))
    checked_in_verbose_report = json.loads(verbose_report_path.read_text(encoding="utf-8"))
    checked_in_decision_summary = json.loads(decision_summary_path.read_text(encoding="utf-8"))
    checked_in_risk_review = json.loads(risk_review_path.read_text(encoding="utf-8"))
    checked_in_calibration_follow_up = json.loads(calibration_follow_up_path.read_text(encoding="utf-8"))
    checked_in_run_lineage_index = json.loads(run_lineage_index_path.read_text(encoding="utf-8"))
    checked_in_run_history_view = json.loads(run_history_view_path.read_text(encoding="utf-8"))
    checked_in_mission_control_bundle = json.loads(mission_control_bundle_path.read_text(encoding="utf-8"))
    checked_in_alternative_mission_control_bundle = json.loads(
        alternative_mission_control_bundle_path.read_text(encoding="utf-8")
    )
    checked_in_mission_control_history_view = json.loads(
        mission_control_history_view_path.read_text(encoding="utf-8")
    )
    checked_in_decision_change_review = json.loads(
        decision_change_review_path.read_text(encoding="utf-8")
    )
    checked_in_decision_review_manifest = json.loads(
        decision_review_manifest_path.read_text(encoding="utf-8")
    )
    checked_in_bundle_comparison_manifest = json.loads(
        bundle_comparison_manifest_path.read_text(encoding="utf-8")
    )
    checked_in_bundle_history_manifest = json.loads(
        bundle_history_manifest_path.read_text(encoding="utf-8")
    )
    checked_in_mission_control_bundle_comparison = json.loads(
        mission_control_bundle_comparison_path.read_text(encoding="utf-8")
    )
    assert [record.to_dict() for record in calibration_records] == [
        record.to_dict() for record in expected_records
    ]
    assert [item.to_dict() for item in observed_outcomes] == [
        item.to_dict() for item in build_example_observed_outcomes()
    ]
    assert [record.to_dict() for record in updated_records] == [
        record.to_dict() for record in expected_updated_records
    ]
    assert checked_in_report == expected_report
    assert checked_in_alternative_report == expected_alternative_report
    assert checked_in_calibration_history == expected_calibration_history
    assert checked_in_calibration_pilot_scorecard == expected_calibration_pilot_scorecard
    assert checked_in_counterfactual_replay == expected_counterfactual_replay
    assert checked_in_compact_report == expected_compact_report
    assert checked_in_agent_decision_contract == expected_agent_decision_contract
    assert checked_in_operator_brief == expected_operator_brief
    assert checked_in_verbose_report == expected_verbose_report
    assert checked_in_decision_summary == expected_decision_summary
    assert checked_in_risk_review == expected_risk_review
    assert checked_in_calibration_follow_up == expected_calibration_follow_up
    assert checked_in_run_lineage_index == expected_run_lineage_index
    assert checked_in_run_history_view == expected_run_history_view
    assert checked_in_mission_control_bundle == expected_mission_control_bundle
    assert checked_in_alternative_mission_control_bundle == expected_alternative_mission_control_bundle
    assert checked_in_mission_control_history_view == expected_mission_control_history_view
    assert checked_in_decision_change_review == expected_decision_change_review
    assert checked_in_decision_review_manifest == expected_decision_review_manifest
    assert checked_in_bundle_comparison_manifest == expected_bundle_comparison_manifest
    assert checked_in_bundle_history_manifest == expected_bundle_history_manifest
    assert checked_in_mission_control_bundle_comparison == expected_mission_control_bundle_comparison


def test_checked_in_golden_packet_matches_example_fixture() -> None:
    root = PROJECT_ROOT
    packet_path = root / "artifacts" / "goldens" / "example_simulation_packet.json"
    minimal_packet_path = root / "artifacts" / "goldens" / "example_minimal_simulation_packet.json"
    result_path = root / "artifacts" / "goldens" / "example_simulation_result.json"

    checked_in_packet = load_simulation_packet(packet_path)
    checked_in_minimal_packet = load_simulation_packet(minimal_packet_path)
    checked_in_result = load_simulation_result(result_path)
    packet = build_example_simulation_packet()
    minimal_packet = build_minimal_example_simulation_packet()
    result = build_example_simulation_result()

    assert checked_in_packet.to_dict() == packet.to_dict()
    assert checked_in_minimal_packet.to_dict() == minimal_packet.to_dict()
    assert checked_in_result.to_dict() == result.to_dict()


def test_checked_in_default_scoring_config_matches_default_builder() -> None:
    root = PROJECT_ROOT
    config_path = root / "configs" / "default_branch_scoring_config.json"

    checked_in = load_scoring_config(config_path)
    expected = build_default_branch_scoring_config()

    assert scoring_config_to_dict(checked_in) == scoring_config_to_dict(expected)


def test_checked_in_default_decision_review_policy_matches_default_builder() -> None:
    root = PROJECT_ROOT
    config_path = root / "configs" / "default_decision_review_policy.json"

    checked_in = load_decision_review_policy(config_path)
    expected = build_default_decision_review_policy_config()

    assert decision_review_policy_to_dict(checked_in) == decision_review_policy_to_dict(expected)
