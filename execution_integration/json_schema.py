"""JSON Schema for execution proposal artifacts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from simulation_layer.io.json_schema import build_observed_outcome_schema
from simulation_layer.io.serde import write_json


SCHEMA_URI = "https://json-schema.org/draft/2020-12/schema"


def _non_empty_string_schema() -> dict[str, Any]:
    return {"type": "string", "minLength": 1}


def build_execution_proposal_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "ExecutionProposal",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "simulation_id": _non_empty_string_schema(),
            "goal_id": _non_empty_string_schema(),
            "favored_scenario_id": _non_empty_string_schema(),
            "decision_reason": _non_empty_string_schema(),
            "status": {"type": "string", "enum": ["proposed", "approved_for_handoff", "handed_off"]},
            "approval": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "approved_by": _non_empty_string_schema(),
                    "approval_reason": _non_empty_string_schema(),
                    "approved_at": {"type": "string", "format": "date-time"},
                    "source_review_ref": {"type": ["string", "null"]},
                },
                "required": ["approved_by", "approval_reason", "approved_at", "source_review_ref"],
            },
            "execution_intent": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "intent_kind": _non_empty_string_schema(),
                    "scenario_id": _non_empty_string_schema(),
                    "validation_step_name": _non_empty_string_schema(),
                    "validation_step_description": _non_empty_string_schema(),
                    "why_this_next": _non_empty_string_schema(),
                    "destination_system": _non_empty_string_schema(),
                    "execution_mode": {"type": "string", "enum": ["manual_handoff", "queued_request"]},
                    "requested_by": {"type": ["string", "null"]},
                },
                "required": [
                    "intent_kind",
                    "scenario_id",
                    "validation_step_name",
                    "validation_step_description",
                    "why_this_next",
                    "destination_system",
                    "execution_mode",
                    "requested_by",
                ],
            },
            "source_artifacts": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "source_bundle_ref": {"type": ["string", "null"]},
                    "source_bundle_schema_version": _non_empty_string_schema(),
                    "packet_lineage_id": _non_empty_string_schema(),
                    "result_lineage_id": _non_empty_string_schema(),
                    "decision_review_ref": {"type": ["string", "null"]},
                    "decision_review_posture": {"type": ["string", "null"]},
                },
                "required": [
                    "source_bundle_ref",
                    "source_bundle_schema_version",
                    "packet_lineage_id",
                    "result_lineage_id",
                    "decision_review_ref",
                    "decision_review_posture",
                ],
            },
        },
        "required": [
            "schema_version",
            "generated_at",
            "simulation_id",
            "goal_id",
            "favored_scenario_id",
            "decision_reason",
            "status",
            "approval",
            "execution_intent",
            "source_artifacts",
        ],
    }


def build_execution_outcome_handoff_schema() -> dict[str, Any]:
    observed_outcome_schema = build_observed_outcome_schema()
    return {
        "$schema": SCHEMA_URI,
        "title": "ExecutionOutcomeHandoff",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "simulation_id": _non_empty_string_schema(),
            "goal_id": _non_empty_string_schema(),
            "scenario_id": _non_empty_string_schema(),
            "observed_at": {"type": "string", "format": "date-time"},
            "outcome_status": {"type": "string", "enum": ["observed", "partial", "invalidated"]},
            "execution_completion_status": {
                "type": "string",
                "enum": ["completed", "partial", "cancelled"],
            },
            "validation_step_name": _non_empty_string_schema(),
            "destination_system": _non_empty_string_schema(),
            "source_artifacts": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "source_proposal_ref": {"type": ["string", "null"]},
                    "source_bundle_ref": {"type": ["string", "null"]},
                    "packet_lineage_id": _non_empty_string_schema(),
                    "result_lineage_id": _non_empty_string_schema(),
                    "decision_review_ref": {"type": ["string", "null"]},
                    "approval_source_review_ref": {"type": ["string", "null"]},
                },
                "required": [
                    "source_proposal_ref",
                    "source_bundle_ref",
                    "packet_lineage_id",
                    "result_lineage_id",
                    "decision_review_ref",
                    "approval_source_review_ref",
                ],
            },
            "observed_outcome_seed": observed_outcome_schema,
        },
        "required": [
            "schema_version",
            "generated_at",
            "simulation_id",
            "goal_id",
            "scenario_id",
            "observed_at",
            "outcome_status",
            "execution_completion_status",
            "validation_step_name",
            "destination_system",
            "source_artifacts",
            "observed_outcome_seed",
        ],
    }


def build_execution_run_state_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "ExecutionRunState",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "simulation_id": _non_empty_string_schema(),
            "goal_id": _non_empty_string_schema(),
            "scenario_id": _non_empty_string_schema(),
            "status": {"type": "string", "enum": ["approved_for_handoff", "outcome_recorded"]},
            "destination_system": _non_empty_string_schema(),
            "validation_step_name": _non_empty_string_schema(),
            "proposal_ref": {"type": ["string", "null"]},
            "outcome_ref": {"type": ["string", "null"]},
            "output_files": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "summary": {"type": "object"},
        },
        "required": [
            "schema_version",
            "simulation_id",
            "goal_id",
            "scenario_id",
            "status",
            "destination_system",
            "validation_step_name",
            "proposal_ref",
            "outcome_ref",
            "output_files",
            "summary",
        ],
    }


def write_schema_artifacts(output_dir: str | Path) -> dict[str, Path]:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    proposal_path = root / "execution_proposal.schema.json"
    handoff_path = root / "execution_outcome_handoff.schema.json"
    run_state_path = root / "execution_run_state.schema.json"
    write_json(proposal_path, build_execution_proposal_schema())
    write_json(handoff_path, build_execution_outcome_handoff_schema())
    write_json(run_state_path, build_execution_run_state_schema())
    return {
        "execution_proposal.schema.json": proposal_path,
        "execution_outcome_handoff.schema.json": handoff_path,
        "execution_run_state.schema.json": run_state_path,
    }
