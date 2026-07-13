"""Simulation Layer public package surface."""

from importlib import import_module

_EXPORTS_BY_MODULE = {
    ".version": ["SIMULATOR_VERSION"],
    ".calibration.analysis": ["build_calibration_history_view", "build_calibration_report"],
    ".calibration": [
        "build_counterfactual_replay_corpus",
        "build_pending_calibration_records",
        "update_calibration_record",
        "update_calibration_records",
    ],
    ".outputs.decision_review_config": [
        "AssumptionChangeThresholds",
        "CalibrationThresholds",
        "ConfidenceDeltaThresholds",
        "DecisionReviewPolicyConfig",
        "ExternalActorThresholds",
        "MissingInformationThresholds",
        "PolicyMetadata",
        "PosturePolicy",
        "RiskThresholds",
        "build_default_decision_review_policy_config",
        "decision_review_policy_from_dict",
        "decision_review_policy_to_dict",
        "load_decision_review_policy",
        "write_decision_review_policy",
    ],
    ".modeling.actor_relationship_graph": ["ActorRelationshipGraphModel"],
    ".modeling.actor_society": ["ActorSocietyModel"],
    ".contracts": [
        "Assumption",
        "ActorInteractionEvent",
        "ActorRelationshipEdgeSummary",
        "ActorRelationshipGraphAssessment",
        "ActorResponseProjection",
        "ActorSocietyCycle",
        "BranchConditionedModifier",
        "BranchSelectedPhaseAdjustment",
        "CalibrationRecord",
        "ComparisonSummary",
        "ConditionalBranchOutcome",
        "ConfidenceBand",
        "Criterion",
        "CriterionScore",
        "EnvironmentAssessment",
        "EnvironmentFactor",
        "ExternalActorAssessment",
        "ExternalActorRelationshipEdge",
        "ExternalActorProjection",
        "GoalPacket",
        "KernelSnapshotPacket",
        "LineageRecord",
        "ObservedActorResponseSignal",
        "ObservedOutcome",
        "RiskMap",
        "RoleInteractionAssessment",
        "RoleProjection",
        "RunMetadata",
        "ScenarioPacket",
        "ScenarioProgressStep",
        "ScenarioResult",
        "ShadowExecutionStep",
        "ScoreScale",
        "ScoringFramework",
        "SimulationPacket",
        "SimulationResultPacket",
        "UncertaintyRange",
        "ValidationStep",
    ],
    ".scoring.engine": ["BranchComparisonEngine"],
    ".scoring.sensitivity": [
        "evaluate_with_assumption_confidence_overrides",
        "packet_with_assumption_confidence_overrides",
    ],
    ".examples.fixtures": [
        "build_example_simulation_packet",
        "build_example_simulation_result",
        "build_minimal_example_simulation_packet",
    ],
    ".outputs.run_history": ["build_run_history_view", "build_run_lineage_index", "load_run_lineage_index"],
    ".io.json_schema": [
        "build_bundle_comparison_manifest_schema",
        "build_bundle_history_manifest_schema",
        "build_calibration_record_schema",
        "build_calibration_history_view_schema",
        "build_calibration_report_schema",
        "build_calibration_follow_up_view_schema",
        "build_agent_decision_contract_schema",
        "build_calibration_pilot_scorecard_schema",
        "build_compact_result_report_schema",
        "build_counterfactual_replay_corpus_schema",
        "build_decision_change_review_schema",
        "build_decision_review_manifest_schema",
        "build_decision_summary_view_schema",
        "build_operator_brief_schema",
        "build_mission_control_bundle_comparison_schema",
        "build_mission_control_history_view_schema",
        "build_mission_control_bundle_schema",
        "build_observed_outcome_schema",
        "build_risk_review_view_schema",
        "build_run_history_view_schema",
        "build_run_lineage_index_schema",
        "build_schema_artifacts",
        "build_simulation_packet_schema",
        "build_simulation_result_schema",
        "build_verbose_result_report_schema",
        "write_schema_artifacts",
    ],
    ".outputs.mission_control": [
        "build_bundle_comparison_manifest",
        "build_bundle_history_manifest",
        "build_decision_change_review",
        "build_decision_review_manifest",
        "build_missing_information_delta_summary",
        "build_mission_control_bundle",
        "build_mission_control_bundle_comparison",
        "build_mission_control_history_view",
        "build_mission_control_bundle_from_run_directory",
        "load_mission_control_bundle",
    ],
    ".outputs.reports": [
        "SimulationResultComposer",
        "build_calibration_follow_up_view",
        "build_agent_decision_contract",
        "build_compact_result_report",
        "build_decision_summary_view",
        "build_operator_brief",
        "build_risk_review_view",
        "render_operator_brief_markdown",
        "build_verbose_result_report",
    ],
    ".modeling.environment_model": ["EnvironmentModel"],
    ".modeling.external_actor_model": ["ExternalActorModel"],
    ".modeling.role_model": ["RoleInteractionModel"],
    ".modeling.shadow_execution": ["ShadowExecutionModel"],
    ".scoring.config": [
        "BranchScoringConfig",
        "EnvironmentModelConfig",
        "ExternalActorModelConfig",
        "RoleModelConfig",
        "build_default_branch_scoring_config",
        "load_scoring_config",
        "scoring_config_from_dict",
        "scoring_config_to_dict",
        "write_scoring_config",
    ],
    ".modeling.scenario_builder": [
        "CandidatePlanInput",
        "build_scenarios",
        "build_simulation_packet_from_candidates",
        "canonicalize_scenario_id",
        "normalize_candidate_plan",
    ],
    ".scoring.policies": ["BranchScoringPolicies"],
    ".io.serde": [
        "load_calibration_records",
        "load_observed_outcomes",
        "load_simulation_packet",
        "load_simulation_result",
        "simulation_packet_from_dict",
        "simulation_result_from_dict",
        "write_json",
    ],
}

__all__ = [name for names in _EXPORTS_BY_MODULE.values() for name in names]
_MODULE_BY_EXPORT = {
    export_name: module_name
    for module_name, export_names in _EXPORTS_BY_MODULE.items()
    for export_name in export_names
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
