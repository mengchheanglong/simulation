"""Schemas for world runtime artifacts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from simulation_layer.io.serde import write_json


SCHEMA_URI = "https://json-schema.org/draft/2020-12/schema"


def _non_empty_string_schema() -> dict[str, Any]:
    return {"type": "string", "minLength": 1}


def build_world_runtime_seed_packet_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "WorldRuntimeSeedPacket",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "simulation_id": _non_empty_string_schema(),
            "goal_id": _non_empty_string_schema(),
            "decision_question": _non_empty_string_schema(),
            "favored_scenario_id": _non_empty_string_schema(),
            "runtime_budget": _non_empty_string_schema(),
            "cycle_limit": {"type": "integer", "minimum": 1},
            "stress_note": {"type": ["string", "null"]},
            "runtime_mode": _non_empty_string_schema(),
            "source_artifacts": {"type": "object"},
            "interventions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "intervention_id": _non_empty_string_schema(),
                        "intervention_kind": _non_empty_string_schema(),
                        "trigger_source": _non_empty_string_schema(),
                        "target_actor_ids": {"type": "array", "items": {"type": "string"}},
                        "intensity": {"type": "number", "minimum": 0.0, "maximum": 10.0},
                        "expected_effect": _non_empty_string_schema(),
                        "notes": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": [
                        "intervention_id",
                        "intervention_kind",
                        "trigger_source",
                        "target_actor_ids",
                        "intensity",
                        "expected_effect",
                        "notes",
                    ],
                },
            },
            "activation_sets": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "cycle_index": {"type": "integer", "minimum": 1},
                        "active_actor_ids": {"type": "array", "items": {"type": "string"}},
                        "applied_intervention_ids": {"type": "array", "items": {"type": "string"}},
                        "activation_reason": _non_empty_string_schema(),
                    },
                    "required": [
                        "cycle_index",
                        "active_actor_ids",
                        "applied_intervention_ids",
                        "activation_reason",
                    ],
                },
            },
            "seed_state": {"type": "object"},
        },
        "required": [
            "schema_version",
            "generated_at",
            "simulation_id",
            "goal_id",
            "decision_question",
            "favored_scenario_id",
            "runtime_budget",
            "cycle_limit",
            "stress_note",
            "runtime_mode",
            "source_artifacts",
            "interventions",
            "activation_sets",
            "seed_state",
        ],
    }


def build_world_runtime_preparation_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "WorldRuntimePreparation",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "simulation_id": _non_empty_string_schema(),
            "favored_scenario_id": _non_empty_string_schema(),
            "runtime_budget": _non_empty_string_schema(),
            "cycle_limit": {"type": "integer", "minimum": 1},
            "stress_note": {"type": ["string", "null"]},
            "source_bundle_ref": {"type": ["string", "null"]},
            "preparation_summary": {"type": "object"},
            "interventions": {"type": "array", "items": {"type": "object"}},
            "activation_sets": {"type": "array", "items": {"type": "object"}},
        },
        "required": [
            "schema_version",
            "generated_at",
            "simulation_id",
            "favored_scenario_id",
            "runtime_budget",
            "cycle_limit",
            "stress_note",
            "source_bundle_ref",
            "preparation_summary",
            "interventions",
            "activation_sets",
        ],
    }


def build_world_runtime_summary_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "WorldRuntimeSummary",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "simulation_id": _non_empty_string_schema(),
            "favored_scenario_id": _non_empty_string_schema(),
            "cycle_count": {"type": "integer", "minimum": 1},
            "runtime_budget": _non_empty_string_schema(),
            "runtime_mode": _non_empty_string_schema(),
            "dominant_runtime_signal": _non_empty_string_schema(),
            "final_uncertainty_pressure": {"type": "number", "minimum": 0.0},
            "final_watchpoint_pressure": {"type": "number", "minimum": 0.0},
            "final_ecosystem_pressure": {"type": "number", "minimum": 0.0},
            "intervention_count": {"type": "integer", "minimum": 0},
            "cycle_summaries": {"type": "array", "items": {"type": "object"}, "minItems": 1},
        },
        "required": [
            "schema_version",
            "generated_at",
            "simulation_id",
            "favored_scenario_id",
            "cycle_count",
            "runtime_budget",
            "runtime_mode",
            "dominant_runtime_signal",
            "final_uncertainty_pressure",
            "final_watchpoint_pressure",
            "final_ecosystem_pressure",
            "intervention_count",
            "cycle_summaries",
        ],
    }


def build_world_runtime_report_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "WorldRuntimeReport",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "generated_at": {"type": "string", "format": "date-time"},
            "simulation_id": _non_empty_string_schema(),
            "favored_scenario_id": _non_empty_string_schema(),
            "runtime_budget": _non_empty_string_schema(),
            "report_summary": {"type": "object"},
            "key_runtime_observations": {
                "type": "array",
                "items": {"type": "string"},
                "minItems": 1,
            },
        },
        "required": [
            "schema_version",
            "generated_at",
            "simulation_id",
            "favored_scenario_id",
            "runtime_budget",
            "report_summary",
            "key_runtime_observations",
        ],
    }


def build_world_runtime_run_state_schema() -> dict[str, Any]:
    return {
        "$schema": SCHEMA_URI,
        "title": "WorldRuntimeRunState",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "schema_version": _non_empty_string_schema(),
            "simulation_id": _non_empty_string_schema(),
            "favored_scenario_id": _non_empty_string_schema(),
            "status": {"type": "string", "enum": ["completed"]},
            "runtime_budget": _non_empty_string_schema(),
            "cycle_limit": {"type": "integer", "minimum": 1},
            "preparation_ref": {"type": ["string", "null"]},
            "seed_ref": {"type": ["string", "null"]},
            "output_files": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "summary": {"type": "object"},
        },
        "required": [
            "schema_version",
            "simulation_id",
            "favored_scenario_id",
            "status",
            "runtime_budget",
            "cycle_limit",
            "preparation_ref",
            "seed_ref",
            "output_files",
            "summary",
        ],
    }


def write_schema_artifacts(output_dir: str | Path) -> dict[str, Path]:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    preparation_path = root / "world_runtime_preparation.schema.json"
    seed_path = root / "world_runtime_seed_packet.schema.json"
    summary_path = root / "world_runtime_summary.schema.json"
    report_path = root / "world_runtime_report.schema.json"
    run_state_path = root / "world_runtime_run_state.schema.json"
    write_json(preparation_path, build_world_runtime_preparation_schema())
    write_json(seed_path, build_world_runtime_seed_packet_schema())
    write_json(summary_path, build_world_runtime_summary_schema())
    write_json(report_path, build_world_runtime_report_schema())
    write_json(run_state_path, build_world_runtime_run_state_schema())
    return {
        "world_runtime_preparation.schema.json": preparation_path,
        "world_runtime_seed_packet.schema.json": seed_path,
        "world_runtime_summary.schema.json": summary_path,
        "world_runtime_report.schema.json": report_path,
        "world_runtime_run_state.schema.json": run_state_path,
    }
