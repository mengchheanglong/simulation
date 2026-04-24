"""Example report, history, and Mission Control artifact builders."""

from __future__ import annotations

from pathlib import Path

from ..outputs.mission_control import (
    build_alternative_example_bundle,
    build_bundle_comparison_manifest,
    build_bundle_history_manifest,
    build_decision_change_review,
    build_decision_review_manifest,
    build_mission_control_bundle,
    build_mission_control_bundle_comparison,
    build_mission_control_history_view,
)
from ..outputs.reports import (
    build_agent_decision_contract,
    build_calibration_follow_up_view,
    build_compact_result_report,
    build_decision_summary_view,
    build_operator_brief,
    build_risk_review_view,
    build_verbose_result_report,
)
from ..outputs.run_history import build_run_history_view, build_run_lineage_index
from .calibration_examples import (
    build_example_calibration_history_view,
    build_example_calibration_report,
    build_example_alternative_calibration_report,
    update_example_calibration_records,
)
from .framework_examples import EXAMPLE_HISTORY_GENERATED_AT
from .packet_examples import build_example_simulation_packet, build_example_simulation_result

def build_example_decision_summary_view():
    return build_decision_summary_view(build_example_simulation_result())

def build_example_operator_brief():
    return build_operator_brief(
        build_example_simulation_packet(),
        build_example_simulation_result(),
    )

def build_example_agent_decision_contract():
    return build_agent_decision_contract(
        build_example_simulation_packet(),
        build_example_simulation_result(),
    )

def build_example_risk_review_view():
    return build_risk_review_view(build_example_simulation_result())

def build_example_calibration_follow_up_view():
    return build_calibration_follow_up_view(build_example_calibration_report())

def build_example_run_lineage_index():
    packet = build_example_simulation_packet()
    result = build_example_simulation_result()
    updated_records = update_example_calibration_records()
    calibration_report = build_example_calibration_report()
    return build_run_lineage_index(
        packet,
        result,
        calibration_records=updated_records,
        calibration_report=calibration_report,
    )

def build_example_run_history_view():
    return build_run_history_view(
        [build_example_run_lineage_index()],
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
    )

def build_example_mission_control_bundle():
    packet = build_example_simulation_packet()
    result = build_example_simulation_result()
    updated_records = update_example_calibration_records()
    calibration_report = build_example_calibration_report()
    compact_report = build_compact_result_report(result)
    decision_summary = build_example_decision_summary_view()
    risk_review = build_example_risk_review_view()
    calibration_follow_up = build_example_calibration_follow_up_view()
    run_lineage_index = build_example_run_lineage_index()
    return build_mission_control_bundle(
        packet,
        result,
        calibration_records=updated_records,
        calibration_report=calibration_report,
        compact_report=compact_report,
        decision_summary=decision_summary,
        risk_review=risk_review,
        calibration_follow_up=calibration_follow_up,
        run_lineage_index=run_lineage_index,
    )

def build_example_alternative_mission_control_bundle():
    return build_alternative_example_bundle(build_example_mission_control_bundle())

def build_example_mission_control_bundle_comparison():
    return build_mission_control_bundle_comparison(
        [
            build_example_mission_control_bundle(),
            build_example_alternative_mission_control_bundle(),
        ],
        baseline_simulation_id="sim_branch_compare_001",
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
    )

def build_example_mission_control_history_view():
    return build_mission_control_history_view(
        [
            build_example_mission_control_bundle(),
            build_example_alternative_mission_control_bundle(),
        ],
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
    )

def build_example_decision_change_review():
    return build_decision_change_review(
        [
            build_example_mission_control_bundle(),
            build_example_alternative_mission_control_bundle(),
        ],
        baseline_simulation_id="sim_branch_compare_001",
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
    )

def build_example_decision_review_manifest():
    return build_decision_review_manifest(
        bundle_paths=[
            str((Path("artifacts") / "goldens" / "example_mission_control_bundle.json")),
            str((Path("artifacts") / "goldens" / "example_alternative_mission_control_bundle.json")),
        ],
        review_output_path=Path("artifacts") / "goldens" / "example_decision_change_review.json",
        review=build_example_decision_change_review(),
        baseline_simulation_id="sim_branch_compare_001",
    )

def build_example_bundle_comparison_manifest():
    return build_bundle_comparison_manifest(
        bundle_paths=[
            str((Path("artifacts") / "goldens" / "example_mission_control_bundle.json")),
            str((Path("artifacts") / "goldens" / "example_alternative_mission_control_bundle.json")),
        ],
        comparison_output_path=Path("artifacts") / "goldens" / "example_mission_control_bundle_comparison.json",
        comparison=build_example_mission_control_bundle_comparison(),
        baseline_simulation_id="sim_branch_compare_001",
    )

def build_example_bundle_history_manifest():
    return build_bundle_history_manifest(
        bundle_paths=[
            str((Path("artifacts") / "goldens" / "example_mission_control_bundle.json")),
            str((Path("artifacts") / "goldens" / "example_alternative_mission_control_bundle.json")),
        ],
        history_output_path=Path("artifacts") / "goldens" / "example_mission_control_history_view.json",
        history=build_example_mission_control_history_view(),
    )

