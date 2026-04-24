"""Schemas for learning pipeline proposal artifacts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from simulation_layer.io.serde import write_json


SCHEMA_URI = "https://json-schema.org/draft/2020-12/schema"


def _non_empty_string_schema() -> dict[str, Any]:
    return {"type": "string", "minLength": 1}


def build_config_patch_proposal_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "ConfigPatchProposal",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "target_config": _non_empty_string_schema(),
            "status": {"type": "string", "enum": ["no_change", "proposed"]},
            "urgency": {"type": "string", "enum": ["low", "medium", "high"]},
            "reasons": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "proposed_changes": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "config_path": _non_empty_string_schema(),
                        "action": {"type": "string", "enum": ["review", "tighten", "loosen", "inspect"]},
                        "suggested_direction": {
                            "type": "string",
                            "enum": ["increase", "decrease", "inspect", "stabilize"],
                        },
                        "current_value": {},
                        "rationale": _non_empty_string_schema(),
                    },
                    "required": [
                        "config_path",
                        "action",
                        "suggested_direction",
                        "current_value",
                        "rationale",
                    ],
                },
            },
        },
        "required": [
            "schema_version",
            "target_config",
            "status",
            "urgency",
            "reasons",
            "proposed_changes",
        ],
    }


def build_learning_update_proposal_schema() -> dict[str, Any]:
    patch_ref = build_config_patch_proposal_schema()
    return {
        "$schema": SCHEMA_URI,
        "title": "LearningUpdateProposal",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "status": {"type": "string", "enum": ["stable", "watch", "review_required"]},
            "latest_readiness_status": {"type": "string", "enum": ["ready", "watch", "needs_attention"]},
            "learning_priorities": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "source_inputs": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "calibration_history_ref": {"type": ["string", "null"]},
                    "scoring_config_ref": {"type": ["string", "null"]},
                    "decision_review_policy_ref": {"type": ["string", "null"]},
                    "counterfactual_replay_ref": {"type": ["string", "null"]},
                },
                "required": [
                    "calibration_history_ref",
                    "scoring_config_ref",
                    "decision_review_policy_ref",
                    "counterfactual_replay_ref",
                ],
            },
            "counterfactual_replay_summary": {
                "anyOf": [
                    {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "case_count": {"type": "integer", "minimum": 0},
                            "favored_path_change_count": {"type": "integer", "minimum": 0},
                            "top_changed_sections": {"type": "array", "items": {"type": "string"}},
                            "top_learning_signals": {"type": "array", "items": {"type": "string"}},
                        },
                        "required": [
                            "case_count",
                            "favored_path_change_count",
                            "top_changed_sections",
                            "top_learning_signals",
                        ],
                    },
                    {"type": "null"},
                ],
            },
            "scoring_config_patch": patch_ref,
            "decision_review_policy_patch": patch_ref,
            "notes": {"type": "array", "items": {"type": "string"}, "minItems": 1},
        },
        "required": [
            "schema_version",
            "generated_at",
            "status",
            "latest_readiness_status",
            "learning_priorities",
            "source_inputs",
            "counterfactual_replay_summary",
            "scoring_config_patch",
            "decision_review_policy_patch",
            "notes",
        ],
    }


def build_learning_run_state_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "LearningRunState",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "status": {"type": "string", "enum": ["stable", "watch", "review_required"]},
            "latest_readiness_status": {"type": "string", "enum": ["ready", "watch", "needs_attention"]},
            "proposal_ref": {"type": ["string", "null"]},
            "output_files": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "summary": {"type": "object"},
        },
        "required": [
            "schema_version",
            "status",
            "latest_readiness_status",
            "proposal_ref",
            "output_files",
            "summary",
        ],
    }


def write_schema_artifacts(output_dir: str | Path) -> dict[str, Path]:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    learning_path = root / "learning_update_proposal.schema.json"
    patch_path = root / "config_patch_proposal.schema.json"
    run_state_path = root / "learning_run_state.schema.json"
    write_json(learning_path, build_learning_update_proposal_schema())
    write_json(patch_path, build_config_patch_proposal_schema())
    write_json(run_state_path, build_learning_run_state_schema())
    return {
        "learning_update_proposal.schema.json": learning_path,
        "config_patch_proposal.schema.json": patch_path,
        "learning_run_state.schema.json": run_state_path,
    }
