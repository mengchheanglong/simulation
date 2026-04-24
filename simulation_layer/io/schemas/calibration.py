"""Schema builders for calibration artifacts."""

from __future__ import annotations

from typing import Any

from .common import *  # noqa: F401,F403

def build_calibration_report_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "CalibrationReport",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "lineage": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "lineage_id": _non_empty_string_schema(),
                    "parent_lineage_id": {"type": ["string", "null"]},
                    "source_kind": _non_empty_string_schema(),
                    "source_ref": _non_empty_string_schema(),
                    "source_result_lineage_ids": {"type": "array", "items": {"type": "string"}},
                },
                "required": [
                    "lineage_id",
                    "parent_lineage_id",
                    "source_kind",
                    "source_ref",
                    "source_result_lineage_ids",
                ],
            },
            "total_records": {"type": "integer", "minimum": 0},
            "observed_records": {"type": "integer", "minimum": 0},
            "status_counts": {"type": "object", "additionalProperties": {"type": "integer", "minimum": 0}},
            "metrics": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "mean_absolute_score_error": {"type": "number", "minimum": 0.0},
                    "mean_absolute_evidence_gap": {"type": "number", "minimum": 0.0},
                    "invalidated_rate": _number_range_schema(0.0, 1.0),
                    "partial_rate": _number_range_schema(0.0, 1.0),
                    "observed_actor_response_records": {"type": "integer", "minimum": 0},
                    "actor_response_kind_match_rate": _number_range_schema(0.0, 1.0),
                    "actor_response_timing_match_rate": _number_range_schema(0.0, 1.0),
                    "mean_actor_response_intensity_gap": {"type": "number", "minimum": 0.0},
                },
                "required": [
                    "mean_absolute_score_error",
                    "mean_absolute_evidence_gap",
                    "invalidated_rate",
                    "partial_rate",
                    "observed_actor_response_records",
                    "actor_response_kind_match_rate",
                    "actor_response_timing_match_rate",
                    "mean_actor_response_intensity_gap",
                ],
            },
            "calibration_readiness": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "status": {"type": "string", "enum": ["ready", "watch", "needs_attention"]},
                    "observed_coverage": _number_range_schema(0.0, 1.0),
                    "actor_response_coverage": _number_range_schema(0.0, 1.0),
                    "reasons": _string_list_schema(min_items=1),
                },
                "required": [
                    "status",
                    "observed_coverage",
                    "actor_response_coverage",
                    "reasons",
                ],
            },
            "mismatch_breakdown": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "score_mismatch": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "mean_absolute_error": {"type": "number", "minimum": 0.0},
                            "worst_scenarios": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "additionalProperties": False,
                                    "properties": {
                                        "scenario_id": _non_empty_string_schema(),
                                        "absolute_error": {"type": "number", "minimum": 0.0},
                                    },
                                    "required": ["scenario_id", "absolute_error"],
                                },
                            },
                        },
                        "required": ["mean_absolute_error", "worst_scenarios"],
                    },
                    "evidence_mismatch": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "mean_absolute_gap": {"type": "number", "minimum": 0.0},
                            "worst_scenarios": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "additionalProperties": False,
                                    "properties": {
                                        "scenario_id": _non_empty_string_schema(),
                                        "absolute_gap": {"type": "number", "minimum": 0.0},
                                    },
                                    "required": ["scenario_id", "absolute_gap"],
                                },
                            },
                        },
                        "required": ["mean_absolute_gap", "worst_scenarios"],
                    },
                    "actor_response_mismatch": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "observed_records": {"type": "integer", "minimum": 0},
                            "mean_kind_match_rate": _number_range_schema(0.0, 1.0),
                            "mean_timing_match_rate": _number_range_schema(0.0, 1.0),
                            "mean_intensity_gap": {"type": "number", "minimum": 0.0},
                            "worst_scenarios": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "additionalProperties": False,
                                    "properties": {
                                        "scenario_id": _non_empty_string_schema(),
                                        "kind_match_rate": _number_range_schema(0.0, 1.0),
                                        "timing_match_rate": _number_range_schema(0.0, 1.0),
                                        "mean_intensity_gap": {"type": "number", "minimum": 0.0},
                                    },
                                    "required": [
                                        "scenario_id",
                                        "kind_match_rate",
                                        "timing_match_rate",
                                        "mean_intensity_gap",
                                    ],
                                },
                            },
                        },
                        "required": [
                            "observed_records",
                            "mean_kind_match_rate",
                            "mean_timing_match_rate",
                            "mean_intensity_gap",
                            "worst_scenarios",
                        ],
                    },
                },
                "required": ["score_mismatch", "evidence_mismatch", "actor_response_mismatch"],
            },
            "best_calibrated_scenarios": {
                "type": "array",
                "items": {"type": "object"},
            },
            "worst_calibrated_scenarios": {
                "type": "array",
                "items": {"type": "object"},
            },
            "recurring_miss_patterns": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "pattern": _non_empty_string_schema(),
                        "count": {"type": "integer", "minimum": 1},
                    },
                    "required": ["pattern", "count"],
                },
            },
            "recommendations": _string_list_schema(),
        },
        "required": [
            "schema_version",
            "generated_at",
            "lineage",
            "total_records",
            "observed_records",
            "status_counts",
            "metrics",
            "calibration_readiness",
            "mismatch_breakdown",
            "best_calibrated_scenarios",
            "worst_calibrated_scenarios",
            "recurring_miss_patterns",
            "recommendations",
        ],
    }

def build_calibration_history_view_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "CalibrationHistoryView",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "report_count": {"type": "integer", "minimum": 1},
            "simulation_ids": _string_list_schema(min_items=1),
            "readiness_summary": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "status_counts": {
                        "type": "object",
                        "additionalProperties": {"type": "integer", "minimum": 0},
                    },
                    "latest_status": {"type": "string", "enum": ["ready", "watch", "needs_attention"]},
                    "status_changed": {"type": "boolean"},
                    "latest_reasons": _string_list_schema(min_items=1),
                },
                "required": ["status_counts", "latest_status", "status_changed", "latest_reasons"],
            },
            "metric_trends": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "mean_absolute_score_error_summary": {"type": "object"},
                    "mean_absolute_evidence_gap_summary": {"type": "object"},
                    "actor_response_kind_match_rate_summary": {"type": "object"},
                    "actor_response_timing_match_rate_summary": {"type": "object"},
                    "mean_actor_response_intensity_gap_summary": {"type": "object"},
                },
                "required": [
                    "mean_absolute_score_error_summary",
                    "mean_absolute_evidence_gap_summary",
                    "actor_response_kind_match_rate_summary",
                    "actor_response_timing_match_rate_summary",
                    "mean_actor_response_intensity_gap_summary",
                ],
            },
            "recurring_pattern_totals": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "pattern": _non_empty_string_schema(),
                        "count": {"type": "integer", "minimum": 1},
                    },
                    "required": ["pattern", "count"],
                },
            },
            "learning_priorities": _string_list_schema(),
            "report_summaries": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "simulation_id": _non_empty_string_schema(),
                        "generated_at": {"type": "string", "format": "date-time"},
                        "readiness_status": {"type": "string", "enum": ["ready", "watch", "needs_attention"]},
                        "observed_records": {"type": "integer", "minimum": 0},
                        "mean_absolute_score_error": {"type": "number", "minimum": 0.0},
                        "mean_absolute_evidence_gap": {"type": "number", "minimum": 0.0},
                        "observed_actor_response_records": {"type": "integer", "minimum": 0},
                        "top_recurring_pattern": {"type": ["string", "null"]},
                    },
                    "required": [
                        "simulation_id",
                        "generated_at",
                        "readiness_status",
                        "observed_records",
                        "mean_absolute_score_error",
                        "mean_absolute_evidence_gap",
                        "observed_actor_response_records",
                        "top_recurring_pattern",
                    ],
                },
            },
        },
        "required": [
            "schema_version",
            "generated_at",
            "report_count",
            "simulation_ids",
            "readiness_summary",
            "metric_trends",
            "recurring_pattern_totals",
            "learning_priorities",
            "report_summaries",
        ],
    }


def build_calibration_pilot_scorecard_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "CalibrationPilotScorecard",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "pilot_id": _non_empty_string_schema(),
            "decision_domain": _non_empty_string_schema(),
            "time_window": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "start_date": _non_empty_string_schema(),
                    "end_date": _non_empty_string_schema(),
                },
                "required": ["start_date", "end_date"],
            },
            "pilot_targets": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "target_decision_count": {"type": "integer", "minimum": 1},
                    "actual_decision_count": {"type": "integer", "minimum": 0},
                    "target_completed_run_rate": _number_range_schema(0.0, 1.0),
                    "target_operator_clarity_rate": _number_range_schema(0.0, 1.0),
                    "target_validation_step_usage_rate": _number_range_schema(0.0, 1.0),
                },
                "required": [
                    "target_decision_count",
                    "actual_decision_count",
                    "target_completed_run_rate",
                    "target_operator_clarity_rate",
                    "target_validation_step_usage_rate",
                ],
            },
            "run_summaries": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "simulation_id": _non_empty_string_schema(),
                        "decision_label": _non_empty_string_schema(),
                        "packet_mode": {"type": "string", "enum": ["minimal", "full"]},
                        "operator_brief_used": {"type": "boolean"},
                        "observed_outcome_recorded": {"type": "boolean"},
                        "calibration_report_ready": {"type": "boolean"},
                    },
                    "required": [
                        "simulation_id",
                        "decision_label",
                        "packet_mode",
                        "operator_brief_used",
                        "observed_outcome_recorded",
                        "calibration_report_ready",
                    ],
                },
            },
            "usability_metrics": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "completed_run_rate": _number_range_schema(0.0, 1.0),
                    "median_packet_authoring_minutes": {"type": "number", "minimum": 0.0},
                    "operator_clarity_improved_rate": _number_range_schema(0.0, 1.0),
                    "validation_step_usage_rate": _number_range_schema(0.0, 1.0),
                },
                "required": [
                    "completed_run_rate",
                    "median_packet_authoring_minutes",
                    "operator_clarity_improved_rate",
                    "validation_step_usage_rate",
                ],
            },
            "calibration_context": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "latest_readiness_status": {"type": "string", "enum": ["ready", "watch", "needs_attention"]},
                    "top_learning_priorities": _string_list_schema(),
                    "top_recurring_patterns": _string_list_schema(),
                },
                "required": [
                    "latest_readiness_status",
                    "top_learning_priorities",
                    "top_recurring_patterns",
                ],
            },
            "proof_of_usefulness": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "completed_run_rate_met": {"type": "boolean"},
                    "operator_clarity_rate_met": {"type": "boolean"},
                    "validation_step_usage_rate_met": {"type": "boolean"},
                    "pilot_is_useful": {"type": "boolean"},
                },
                "required": [
                    "completed_run_rate_met",
                    "operator_clarity_rate_met",
                    "validation_step_usage_rate_met",
                    "pilot_is_useful",
                ],
            },
            "recommended_next_bottleneck": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "category": {
                        "type": "string",
                        "enum": [
                            "packet_authoring",
                            "brief_clarity",
                            "provenance",
                            "calibration_interpretation",
                        ],
                    },
                    "rationale": _non_empty_string_schema(),
                },
                "required": ["category", "rationale"],
            },
            "notes": _string_list_schema(),
        },
        "required": [
            "schema_version",
            "pilot_id",
            "decision_domain",
            "time_window",
            "pilot_targets",
            "run_summaries",
            "usability_metrics",
            "calibration_context",
            "proof_of_usefulness",
            "recommended_next_bottleneck",
            "notes",
        ],
    }

def build_calibration_follow_up_view_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "CalibrationFollowUpView",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "lineage": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "lineage_id": _non_empty_string_schema(),
                    "parent_lineage_id": {"type": ["string", "null"]},
                    "source_kind": _non_empty_string_schema(),
                    "source_ref": _non_empty_string_schema(),
                    "source_result_lineage_ids": {"type": "array", "items": {"type": "string"}},
                },
                "required": [
                    "lineage_id",
                    "parent_lineage_id",
                    "source_kind",
                    "source_ref",
                    "source_result_lineage_ids",
                ],
            },
            "observed_records": {"type": "integer", "minimum": 0},
            "calibration_readiness": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "status": {"type": "string", "enum": ["ready", "watch", "needs_attention"]},
                    "observed_coverage": _number_range_schema(0.0, 1.0),
                    "actor_response_coverage": _number_range_schema(0.0, 1.0),
                    "reasons": _string_list_schema(min_items=1),
                },
                "required": [
                    "status",
                    "observed_coverage",
                    "actor_response_coverage",
                    "reasons",
                ],
            },
            "calibration_health": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "mean_absolute_score_error": {"type": "number", "minimum": 0.0},
                    "mean_absolute_evidence_gap": {"type": "number", "minimum": 0.0},
                    "invalidated_rate": _number_range_schema(0.0, 1.0),
                    "partial_rate": _number_range_schema(0.0, 1.0),
                },
                "required": [
                    "mean_absolute_score_error",
                    "mean_absolute_evidence_gap",
                    "invalidated_rate",
                    "partial_rate",
                ],
            },
            "actor_response_health": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "observed_actor_response_records": {"type": "integer", "minimum": 0},
                    "actor_response_kind_match_rate": _number_range_schema(0.0, 1.0),
                    "actor_response_timing_match_rate": _number_range_schema(0.0, 1.0),
                    "mean_actor_response_intensity_gap": {"type": "number", "minimum": 0.0},
                },
                "required": [
                    "observed_actor_response_records",
                    "actor_response_kind_match_rate",
                    "actor_response_timing_match_rate",
                    "mean_actor_response_intensity_gap",
                ],
            },
            "mismatch_breakdown": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "score_mismatch": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "mean_absolute_error": {"type": "number", "minimum": 0.0},
                            "worst_scenarios": {"type": "array", "items": {"type": "object"}},
                        },
                        "required": ["mean_absolute_error", "worst_scenarios"],
                    },
                    "evidence_mismatch": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "mean_absolute_gap": {"type": "number", "minimum": 0.0},
                            "worst_scenarios": {"type": "array", "items": {"type": "object"}},
                        },
                        "required": ["mean_absolute_gap", "worst_scenarios"],
                    },
                    "actor_response_mismatch": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "observed_records": {"type": "integer", "minimum": 0},
                            "mean_kind_match_rate": _number_range_schema(0.0, 1.0),
                            "mean_timing_match_rate": _number_range_schema(0.0, 1.0),
                            "mean_intensity_gap": {"type": "number", "minimum": 0.0},
                            "worst_scenarios": {"type": "array", "items": {"type": "object"}},
                        },
                        "required": [
                            "observed_records",
                            "mean_kind_match_rate",
                            "mean_timing_match_rate",
                            "mean_intensity_gap",
                            "worst_scenarios",
                        ],
                    },
                },
                "required": ["score_mismatch", "evidence_mismatch", "actor_response_mismatch"],
            },
            "priority_patterns": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "pattern": _non_empty_string_schema(),
                        "count": {"type": "integer", "minimum": 1},
                    },
                    "required": ["pattern", "count"],
                },
            },
            "follow_up_actions": _string_list_schema(),
            "review_targets": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "worst_calibrated_scenarios": {"type": "array", "items": {"type": "object"}},
                    "best_calibrated_scenarios": {"type": "array", "items": {"type": "object"}},
                },
                "required": ["worst_calibrated_scenarios", "best_calibrated_scenarios"],
            },
        },
        "required": [
            "schema_version",
            "generated_at",
            "lineage",
            "observed_records",
            "calibration_readiness",
            "calibration_health",
            "actor_response_health",
            "mismatch_breakdown",
            "priority_patterns",
            "follow_up_actions",
            "review_targets",
        ],
    }

