"""Schema builders for contract-shaped artifacts."""

from __future__ import annotations

from typing import Any

from .common import *  # noqa: F401,F403

def build_simulation_packet_schema() -> dict[str, Any]:
    return _schema_document(
        "SimulationPacket",
        "#/$defs/SimulationPacket",
        {
            "properties": {
                "schema_version": _non_empty_string_schema(),
                "simulation_id": _non_empty_string_schema(),
                "decision_question": _non_empty_string_schema(),
                "goal": {"$ref": "#/$defs/GoalPacket"},
                "kernel_snapshot": {"$ref": "#/$defs/KernelSnapshotPacket"},
                "scenarios": {
                    "type": "array",
                    "items": {"$ref": "#/$defs/ScenarioPacket"},
                    "minItems": 2,
                    "maxItems": 5,
                },
                "scoring_framework": {"$ref": "#/$defs/ScoringFramework"},
                "shared_assumptions": {"type": "array", "items": {"$ref": "#/$defs/Assumption"}},
                "requested_by": _non_empty_string_schema(),
                "run_metadata": {"$ref": "#/$defs/RunMetadata"},
                "lineage": {"$ref": "#/$defs/LineageRecord"},
            },
            "required": [
                "schema_version",
                "simulation_id",
                "decision_question",
                "goal",
                "kernel_snapshot",
                "scenarios",
                "scoring_framework",
                "shared_assumptions",
                "requested_by",
                "run_metadata",
                "lineage",
            ],
        },
    )

def build_simulation_result_schema() -> dict[str, Any]:
    return _schema_document(
        "SimulationResultPacket",
        "#/$defs/SimulationResultPacket",
        {
            "properties": {
                "schema_version": _non_empty_string_schema(),
                "simulator_version": _non_empty_string_schema(),
                "simulation_id": _non_empty_string_schema(),
                "evaluated_at": {"type": "string", "format": "date-time"},
                "scenario_results": {
                    "type": "array",
                    "items": {"$ref": "#/$defs/ScenarioResult"},
                    "minItems": 1,
                },
                "comparison": {"$ref": "#/$defs/ComparisonSummary"},
                "recommended_validation_step": {"$ref": "#/$defs/ValidationStep"},
                "confidence_band": {"$ref": "#/$defs/ConfidenceBand"},
                "reasoning_basis": _string_list_schema(min_items=1),
                "run_metadata": {"$ref": "#/$defs/RunMetadata"},
                "source_packet_lineage_id": _non_empty_string_schema(),
                "lineage": {"$ref": "#/$defs/LineageRecord"},
            },
            "required": [
                "schema_version",
                "simulator_version",
                "simulation_id",
                "evaluated_at",
                "scenario_results",
                "comparison",
                "recommended_validation_step",
                "confidence_band",
                "reasoning_basis",
                "run_metadata",
                "source_packet_lineage_id",
                "lineage",
            ],
        },
    )

def build_calibration_record_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "CalibrationRecord",
        "$defs": _base_defs(),
        **_base_defs()["CalibrationRecord"],
    }

def build_observed_outcome_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "ObservedOutcome",
        "$defs": _base_defs(),
        **_base_defs()["ObservedOutcome"],
    }

