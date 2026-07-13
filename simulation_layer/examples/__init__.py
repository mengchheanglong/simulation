"""Example packet and artifact builders."""

from importlib import import_module

from .builders import FiveQuestionResult, simulate_decision
from .frameworks import get_framework, get_framework_names

__all__ = [
    "build_example_alternative_calibration_report",
    "build_example_alternative_mission_control_bundle",
    "build_example_agent_decision_contract",
    "build_example_bundle_comparison_manifest",
    "build_example_bundle_history_manifest",
    "build_example_calibration_follow_up_view",
    "build_example_calibration_history_view",
    "build_example_calibration_pilot_scorecard",
    "build_example_calibration_report",
    "build_example_counterfactual_replay_corpus",
    "build_example_decision_change_review",
    "build_example_decision_review_manifest",
    "build_example_decision_summary_view",
    "build_example_operator_brief",
    "build_example_external_actor_observed_outcomes",
    "build_example_mission_control_bundle",
    "build_example_mission_control_bundle_comparison",
    "build_example_mission_control_history_view",
    "build_minimal_example_simulation_packet",
    "build_example_observed_outcomes",
    "build_example_risk_review_view",
    "build_example_run_history_view",
    "build_example_run_lineage_index",
    "build_example_simulation_packet",
    "build_example_simulation_result",
    "FiveQuestionResult",
    "get_framework",
    "get_framework_names",
    "simulate_decision",
    "write_default_decision_review_policy_artifact",
    "write_default_scoring_config_artifact",
    "write_golden_fixture_artifacts",
]

_MODULE_BY_EXPORT = {name: ".fixtures" for name in __all__}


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
