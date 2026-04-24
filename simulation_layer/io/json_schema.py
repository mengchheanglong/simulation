"""Compatibility entrypoint for JSON Schema artifact builders."""

from __future__ import annotations

from pathlib import Path

from .schemas.calibration import (
    build_calibration_follow_up_view_schema,
    build_calibration_history_view_schema,
    build_calibration_pilot_scorecard_schema,
    build_calibration_report_schema,
)
from .schemas.contracts import (
    build_calibration_record_schema,
    build_observed_outcome_schema,
    build_simulation_packet_schema,
    build_simulation_result_schema,
)
from .schemas.mission_control import (
    build_bundle_comparison_manifest_schema,
    build_bundle_history_manifest_schema,
    build_decision_change_review_schema,
    build_decision_review_manifest_schema,
    build_mission_control_bundle_comparison_schema,
    build_mission_control_bundle_schema,
    build_mission_control_history_view_schema,
)
from .schemas.outputs import (
    build_agent_decision_contract_schema,
    build_compact_result_report_schema,
    build_counterfactual_replay_corpus_schema,
    build_decision_summary_view_schema,
    build_operator_brief_schema,
    build_risk_review_view_schema,
    build_run_history_view_schema,
    build_run_lineage_index_schema,
    build_verbose_result_report_schema,
)
from .serde import write_json


def build_schema_artifacts() -> dict[str, dict[str, object]]:
    return {
        "simulation_packet.schema.json": build_simulation_packet_schema(),
        "simulation_result.schema.json": build_simulation_result_schema(),
        "compact_result_report.schema.json": build_compact_result_report_schema(),
        "agent_decision_contract.schema.json": build_agent_decision_contract_schema(),
        "operator_brief.schema.json": build_operator_brief_schema(),
        "verbose_result_report.schema.json": build_verbose_result_report_schema(),
        "counterfactual_replay_corpus.schema.json": build_counterfactual_replay_corpus_schema(),
        "decision_summary_view.schema.json": build_decision_summary_view_schema(),
        "risk_review_view.schema.json": build_risk_review_view_schema(),
        "calibration_follow_up_view.schema.json": build_calibration_follow_up_view_schema(),
        "run_lineage_index.schema.json": build_run_lineage_index_schema(),
        "run_history_view.schema.json": build_run_history_view_schema(),
        "mission_control_bundle.schema.json": build_mission_control_bundle_schema(),
        "mission_control_history_view.schema.json": build_mission_control_history_view_schema(),
        "decision_change_review.schema.json": build_decision_change_review_schema(),
        "decision_review_manifest.schema.json": build_decision_review_manifest_schema(),
        "bundle_comparison_manifest.schema.json": build_bundle_comparison_manifest_schema(),
        "bundle_history_manifest.schema.json": build_bundle_history_manifest_schema(),
        "mission_control_bundle_comparison.schema.json": build_mission_control_bundle_comparison_schema(),
        "calibration_record.schema.json": build_calibration_record_schema(),
        "observed_outcome.schema.json": build_observed_outcome_schema(),
        "calibration_report.schema.json": build_calibration_report_schema(),
        "calibration_history_view.schema.json": build_calibration_history_view_schema(),
        "calibration_pilot_scorecard.schema.json": build_calibration_pilot_scorecard_schema(),
    }


def write_schema_artifacts(output_dir: str | Path) -> dict[str, Path]:
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    written: dict[str, Path] = {}
    for filename, schema in build_schema_artifacts().items():
        path = target / filename
        write_json(path, schema)
        written[filename] = path
    return written
