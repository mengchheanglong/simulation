"""Output shaping subpackage for reports, history, and Mission Control artifacts."""

from importlib import import_module

__all__ = [
    "AssumptionChangeThresholds",
    "CalibrationThresholds",
    "ConfidenceDeltaThresholds",
    "DecisionReviewPolicyConfig",
    "ExternalActorThresholds",
    "MissingInformationThresholds",
    "PolicyMetadata",
    "PosturePolicy",
    "RiskThresholds",
    "SimulationResultComposer",
    "build_bundle_comparison_manifest",
    "build_bundle_history_manifest",
    "build_calibration_follow_up_view",
    "build_agent_decision_contract",
    "build_compact_result_report",
    "build_decision_change_review",
    "build_decision_review_manifest",
    "build_decision_summary_view",
    "build_operator_brief",
    "build_default_decision_review_policy_config",
    "build_missing_information_delta_summary",
    "build_mission_control_bundle",
    "build_mission_control_bundle_comparison",
    "build_mission_control_bundle_from_run_directory",
    "build_mission_control_history_view",
    "build_risk_review_view",
    "build_run_history_view",
    "build_run_lineage_index",
    "build_verbose_result_report",
    "render_operator_brief_markdown",
    "decision_review_policy_from_dict",
    "decision_review_policy_to_dict",
    "load_decision_review_policy",
    "load_mission_control_bundle",
    "load_run_lineage_index",
    "write_decision_review_policy",
]

_MODULE_BY_EXPORT = {
    "AssumptionChangeThresholds": ".decision_review_config",
    "CalibrationThresholds": ".decision_review_config",
    "ConfidenceDeltaThresholds": ".decision_review_config",
    "DecisionReviewPolicyConfig": ".decision_review_config",
    "ExternalActorThresholds": ".decision_review_config",
    "MissingInformationThresholds": ".decision_review_config",
    "PolicyMetadata": ".decision_review_config",
    "PosturePolicy": ".decision_review_config",
    "RiskThresholds": ".decision_review_config",
    "SimulationResultComposer": ".reports",
    "build_bundle_comparison_manifest": ".mission_control",
    "build_bundle_history_manifest": ".mission_control",
    "build_calibration_follow_up_view": ".reports",
    "build_agent_decision_contract": ".reports",
    "build_compact_result_report": ".reports",
    "build_decision_change_review": ".mission_control",
    "build_decision_review_manifest": ".mission_control",
    "build_decision_summary_view": ".reports",
    "build_operator_brief": ".reports",
    "build_default_decision_review_policy_config": ".decision_review_config",
    "build_missing_information_delta_summary": ".mission_control",
    "build_mission_control_bundle": ".mission_control",
    "build_mission_control_bundle_comparison": ".mission_control",
    "build_mission_control_bundle_from_run_directory": ".mission_control",
    "build_mission_control_history_view": ".mission_control",
    "build_risk_review_view": ".reports",
    "build_run_history_view": ".run_history",
    "build_run_lineage_index": ".run_history",
    "build_verbose_result_report": ".reports",
    "render_operator_brief_markdown": ".reports",
    "decision_review_policy_from_dict": ".decision_review_config",
    "decision_review_policy_to_dict": ".decision_review_config",
    "load_decision_review_policy": ".decision_review_config",
    "load_mission_control_bundle": ".mission_control",
    "load_run_lineage_index": ".run_history",
    "write_decision_review_policy": ".decision_review_config",
}


def __getattr__(name: str):
    module_name = _MODULE_BY_EXPORT.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = import_module(module_name, __name__)
    value = getattr(module, name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(list(globals().keys()) + __all__)
