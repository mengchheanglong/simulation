"""Artifact-writing helpers for checked-in example files."""

from __future__ import annotations

from pathlib import Path

from ..calibration import build_pending_calibration_records
from ..io.serde import write_json
from ..outputs.decision_review_config import build_default_decision_review_policy_config, write_decision_review_policy
from ..outputs.reports import (
    build_compact_result_report,
    build_verbose_result_report,
    render_operator_brief_markdown,
)
from ..scoring.config import build_default_branch_scoring_config, write_scoring_config
from .calibration_examples import (
    build_example_alternative_calibration_report,
    build_example_calibration_history_view,
    build_example_calibration_pilot_scorecard,
    build_example_calibration_report,
    build_example_external_actor_observed_outcomes,
    build_example_observed_outcomes,
    update_example_calibration_records,
)
from .counterfactual_examples import build_example_counterfactual_replay_corpus
from .mission_control_examples import (
    build_example_alternative_mission_control_bundle,
    build_example_agent_decision_contract,
    build_example_bundle_comparison_manifest,
    build_example_bundle_history_manifest,
    build_example_calibration_follow_up_view,
    build_example_decision_change_review,
    build_example_decision_review_manifest,
    build_example_decision_summary_view,
    build_example_mission_control_bundle,
    build_example_mission_control_bundle_comparison,
    build_example_mission_control_history_view,
    build_example_operator_brief,
    build_example_risk_review_view,
    build_example_run_history_view,
    build_example_run_lineage_index,
)
from .packet_examples import (
    build_example_simulation_packet,
    build_example_simulation_result,
    build_minimal_example_simulation_packet,
)

def write_golden_fixture_artifacts(output_dir: str | Path) -> dict[str, Path]:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)

    packet = build_example_simulation_packet()
    result = build_example_simulation_result()
    calibration_records = build_pending_calibration_records(result)
    observed_outcomes = build_example_observed_outcomes()
    updated_calibration_records = update_example_calibration_records()
    calibration_report = build_example_calibration_report()
    alternative_calibration_report = build_example_alternative_calibration_report()
    calibration_history_view = build_example_calibration_history_view()
    calibration_pilot_scorecard = build_example_calibration_pilot_scorecard()
    compact_report = build_compact_result_report(result)
    verbose_report = build_verbose_result_report(result)
    decision_summary_view = build_example_decision_summary_view()
    operator_brief = build_example_operator_brief()
    agent_decision_contract = build_example_agent_decision_contract()
    risk_review_view = build_example_risk_review_view()
    calibration_follow_up_view = build_example_calibration_follow_up_view()
    run_lineage_index = build_example_run_lineage_index()
    run_history_view = build_example_run_history_view()
    mission_control_bundle = build_example_mission_control_bundle()
    alternative_mission_control_bundle = build_example_alternative_mission_control_bundle()
    mission_control_history_view = build_example_mission_control_history_view()
    decision_change_review = build_example_decision_change_review()
    decision_review_manifest = build_example_decision_review_manifest()
    mission_control_bundle_comparison = build_example_mission_control_bundle_comparison()
    bundle_comparison_manifest = build_example_bundle_comparison_manifest()
    bundle_history_manifest = build_example_bundle_history_manifest()
    counterfactual_replay_corpus = build_example_counterfactual_replay_corpus()
    written = {
        "example_minimal_simulation_packet.json": root / "example_minimal_simulation_packet.json",
        "example_simulation_packet.json": root / "example_simulation_packet.json",
        "example_simulation_result.json": root / "example_simulation_result.json",
        "example_compact_result_report.json": root / "example_compact_result_report.json",
        "example_verbose_result_report.json": root / "example_verbose_result_report.json",
        "example_decision_summary_view.json": root / "example_decision_summary_view.json",
        "example_operator_brief.json": root / "example_operator_brief.json",
        "example_operator_brief.md": root / "example_operator_brief.md",
        "example_agent_decision_contract.json": root / "example_agent_decision_contract.json",
        "example_risk_review_view.json": root / "example_risk_review_view.json",
        "example_calibration_follow_up_view.json": root / "example_calibration_follow_up_view.json",
        "example_run_lineage_index.json": root / "example_run_lineage_index.json",
        "example_run_history_view.json": root / "example_run_history_view.json",
        "example_mission_control_bundle.json": root / "example_mission_control_bundle.json",
        "example_alternative_mission_control_bundle.json": root / "example_alternative_mission_control_bundle.json",
        "example_mission_control_history_view.json": root / "example_mission_control_history_view.json",
        "example_decision_change_review.json": root / "example_decision_change_review.json",
        "example_decision_review_manifest.json": root / "example_decision_review_manifest.json",
        "example_mission_control_bundle_comparison.json": root / "example_mission_control_bundle_comparison.json",
        "example_bundle_comparison_manifest.json": root / "example_bundle_comparison_manifest.json",
        "example_bundle_history_manifest.json": root / "example_bundle_history_manifest.json",
        "example_calibration_records.json": root / "example_calibration_records.json",
        "example_observed_outcomes.json": root / "example_observed_outcomes.json",
        "example_updated_calibration_records.json": root / "example_updated_calibration_records.json",
        "example_calibration_report.json": root / "example_calibration_report.json",
        "example_alternative_calibration_report.json": root / "example_alternative_calibration_report.json",
        "example_calibration_history_view.json": root / "example_calibration_history_view.json",
        "example_calibration_pilot_scorecard.json": root / "example_calibration_pilot_scorecard.json",
        "example_counterfactual_replay_corpus.json": root / "example_counterfactual_replay_corpus.json",
    }
    write_json(written["example_minimal_simulation_packet.json"], build_minimal_example_simulation_packet().to_dict())
    write_json(written["example_simulation_packet.json"], packet.to_dict())
    write_json(written["example_simulation_result.json"], result.to_dict())
    write_json(written["example_compact_result_report.json"], compact_report)
    write_json(written["example_verbose_result_report.json"], verbose_report)
    write_json(written["example_decision_summary_view.json"], decision_summary_view)
    write_json(written["example_operator_brief.json"], operator_brief)
    written["example_operator_brief.md"].write_text(
        render_operator_brief_markdown(operator_brief),
        encoding="utf-8",
    )
    write_json(written["example_agent_decision_contract.json"], agent_decision_contract)
    write_json(written["example_risk_review_view.json"], risk_review_view)
    write_json(written["example_calibration_follow_up_view.json"], calibration_follow_up_view)
    write_json(written["example_run_lineage_index.json"], run_lineage_index)
    write_json(written["example_run_history_view.json"], run_history_view)
    write_json(written["example_mission_control_bundle.json"], mission_control_bundle)
    write_json(written["example_alternative_mission_control_bundle.json"], alternative_mission_control_bundle)
    write_json(written["example_mission_control_history_view.json"], mission_control_history_view)
    write_json(written["example_decision_change_review.json"], decision_change_review)
    write_json(written["example_decision_review_manifest.json"], decision_review_manifest)
    write_json(written["example_mission_control_bundle_comparison.json"], mission_control_bundle_comparison)
    write_json(written["example_bundle_comparison_manifest.json"], bundle_comparison_manifest)
    write_json(written["example_bundle_history_manifest.json"], bundle_history_manifest)
    write_json(
        written["example_calibration_records.json"],
        [record.to_dict() for record in calibration_records],
    )
    write_json(
        written["example_observed_outcomes.json"],
        [item.to_dict() for item in observed_outcomes],
    )
    write_json(
        written["example_updated_calibration_records.json"],
        [record.to_dict() for record in updated_calibration_records],
    )
    write_json(
        written["example_calibration_report.json"],
        calibration_report,
    )
    write_json(
        written["example_alternative_calibration_report.json"],
        alternative_calibration_report,
    )
    write_json(
        written["example_calibration_history_view.json"],
        calibration_history_view,
    )
    write_json(
        written["example_calibration_pilot_scorecard.json"],
        calibration_pilot_scorecard,
    )
    write_json(
        written["example_counterfactual_replay_corpus.json"],
        counterfactual_replay_corpus,
    )
    return written

def write_default_scoring_config_artifact(output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_scoring_config(output, build_default_branch_scoring_config())
    return output

def write_default_decision_review_policy_artifact(output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_decision_review_policy(output, build_default_decision_review_policy_config())
    return output

