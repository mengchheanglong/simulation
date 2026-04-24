"""IO subpackage for JSON serialization and schema generation."""

from importlib import import_module

__all__ = [
    "build_bundle_comparison_manifest_schema",
    "build_bundle_history_manifest_schema",
    "build_calibration_follow_up_view_schema",
    "build_calibration_history_view_schema",
    "build_calibration_record_schema",
    "build_calibration_report_schema",
    "build_compact_result_report_schema",
    "build_decision_change_review_schema",
    "build_decision_review_manifest_schema",
    "build_decision_summary_view_schema",
    "build_mission_control_bundle_comparison_schema",
    "build_mission_control_bundle_schema",
    "build_mission_control_history_view_schema",
    "build_observed_outcome_schema",
    "build_risk_review_view_schema",
    "build_run_history_view_schema",
    "build_run_lineage_index_schema",
    "build_schema_artifacts",
    "build_simulation_packet_schema",
    "build_simulation_result_schema",
    "build_verbose_result_report_schema",
    "load_calibration_records",
    "load_observed_outcomes",
    "load_simulation_packet",
    "load_simulation_result",
    "simulation_packet_from_dict",
    "simulation_result_from_dict",
    "write_json",
    "write_schema_artifacts",
]

_MODULE_BY_EXPORT = {
    "build_bundle_comparison_manifest_schema": ".json_schema",
    "build_bundle_history_manifest_schema": ".json_schema",
    "build_calibration_follow_up_view_schema": ".json_schema",
    "build_calibration_history_view_schema": ".json_schema",
    "build_calibration_record_schema": ".json_schema",
    "build_calibration_report_schema": ".json_schema",
    "build_compact_result_report_schema": ".json_schema",
    "build_decision_change_review_schema": ".json_schema",
    "build_decision_review_manifest_schema": ".json_schema",
    "build_decision_summary_view_schema": ".json_schema",
    "build_mission_control_bundle_comparison_schema": ".json_schema",
    "build_mission_control_bundle_schema": ".json_schema",
    "build_mission_control_history_view_schema": ".json_schema",
    "build_observed_outcome_schema": ".json_schema",
    "build_risk_review_view_schema": ".json_schema",
    "build_run_history_view_schema": ".json_schema",
    "build_run_lineage_index_schema": ".json_schema",
    "build_schema_artifacts": ".json_schema",
    "build_simulation_packet_schema": ".json_schema",
    "build_simulation_result_schema": ".json_schema",
    "build_verbose_result_report_schema": ".json_schema",
    "load_calibration_records": ".serde",
    "load_observed_outcomes": ".serde",
    "load_simulation_packet": ".serde",
    "load_simulation_result": ".serde",
    "simulation_packet_from_dict": ".serde",
    "simulation_result_from_dict": ".serde",
    "write_json": ".serde",
    "write_schema_artifacts": ".json_schema",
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
