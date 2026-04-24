"""Manifest helpers for Mission Control CLI artifact paths."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def _serialize_path(path: str | Path) -> str:
    """Preserve caller-supplied path semantics instead of baking in local absolutes."""

    return Path(path).as_posix()


def build_decision_review_manifest(
    *,
    bundle_paths: list[str],
    review_output_path: str | Path,
    review: dict[str, Any],
    baseline_simulation_id: str | None,
) -> dict[str, Any]:
    """Build a compact manifest for the decision review CLI path."""

    output_path = Path(review_output_path)
    manifest_path = output_path.with_name("decision_review_manifest.json")
    return {
        "schema_version": "sim.v0.decision_review_manifest.1",
        "generated_at": review["generated_at"],
        "inputs": {
            "bundle_paths": [_serialize_path(path) for path in bundle_paths],
            "bundle_count": len(bundle_paths),
            "baseline_simulation_id": baseline_simulation_id,
            "policy_reference": dict(review["policy_reference"]),
        },
        "outputs": {
            "decision_change_review_path": _serialize_path(output_path),
            "decision_review_manifest_path": _serialize_path(manifest_path),
        },
        "review_summary": {
            "baseline_simulation_id": review["baseline_simulation_id"],
            "latest_simulation_id": review["latest_simulation_id"],
            "favored_path_changed": review["favored_path_changed"],
            "overall_change_severity": review["overall_change_severity"],
            "operator_posture": review["operator_posture"],
            "review_focus": list(review["review_focus"]),
        },
    }

def build_bundle_comparison_manifest(
    *,
    bundle_paths: list[str],
    comparison_output_path: str | Path,
    comparison: dict[str, Any],
    baseline_simulation_id: str | None,
) -> dict[str, Any]:
    """Build a compact manifest for the bundle comparison CLI path."""

    output_path = Path(comparison_output_path)
    manifest_path = output_path.with_name("bundle_comparison_manifest.json")
    latest_delta = comparison["bundle_deltas"][-1]
    return {
        "schema_version": "sim.v0.bundle_comparison_manifest.1",
        "generated_at": comparison["generated_at"],
        "inputs": {
            "bundle_paths": [_serialize_path(path) for path in bundle_paths],
            "bundle_count": len(bundle_paths),
            "baseline_simulation_id": baseline_simulation_id,
        },
        "outputs": {
            "mission_control_bundle_comparison_path": _serialize_path(output_path),
            "bundle_comparison_manifest_path": _serialize_path(manifest_path),
        },
        "comparison_summary": {
            "baseline_simulation_id": comparison["baseline_simulation_id"],
            "latest_simulation_id": comparison["simulation_ids"][-1],
            "favored_path_changed": comparison["favored_scenario_summary"]["changed"],
            "confidence_delta_latest_vs_baseline": comparison["confidence_summary"]["delta_latest_vs_baseline"],
            "latest_high_sensitivity_assumption_count": comparison["assumption_delta_summary"][
                "latest_high_sensitivity_assumption_count"
            ],
            "latest_external_actor_count": latest_delta["external_actor_count"],
            "changed_sections": [
                section
                for section, changed in (
                    ("favored_scenario", comparison["favored_scenario_summary"]["changed"]),
                    ("assumptions", comparison["assumption_delta_summary"]["confidence_shifts"]
                     or comparison["assumption_delta_summary"]["added_high_sensitivity_assumptions"]
                     or comparison["assumption_delta_summary"]["removed_high_sensitivity_assumptions"]),
                    ("recommendation", comparison["recommendation_delta_summary"]["changed"]),
                    ("risk", comparison["risk_delta_summary"]["changed"]),
                    ("decision_anchors", comparison["decision_anchor_delta_summary"]["changed"]),
                    ("missing_information", comparison["missing_information_delta_summary"]["changed"]),
                    ("external_actors", comparison["external_actor_delta_summary"]["changed"]),
                )
                if changed
            ],
        },
    }

def build_bundle_history_manifest(
    *,
    bundle_paths: list[str],
    history_output_path: str | Path,
    history: dict[str, Any],
) -> dict[str, Any]:
    """Build a compact manifest for the bundle-history CLI path."""

    output_path = Path(history_output_path)
    manifest_path = output_path.with_name("bundle_history_manifest.json")
    latest_snapshot = history["latest_decision_snapshot"]
    return {
        "schema_version": "sim.v0.bundle_history_manifest.1",
        "generated_at": history["generated_at"],
        "inputs": {
            "bundle_paths": [_serialize_path(path) for path in bundle_paths],
            "bundle_count": len(bundle_paths),
        },
        "outputs": {
            "mission_control_history_view_path": _serialize_path(output_path),
            "bundle_history_manifest_path": _serialize_path(manifest_path),
        },
        "history_summary": {
            "latest_simulation_id": latest_snapshot["simulation_id"],
            "latest_favored_scenario_id": latest_snapshot["favored_scenario_id"],
            "confidence_average": history["confidence_summary"]["average"],
            "runs_with_external_actor_assessment": history["external_actor_trend"][
                "runs_with_external_actor_assessment"
            ],
            "top_trend_sections": [
                section
                for section, enabled in (
                    ("favored_scenarios", bool(history["favored_scenario_trend"])),
                    ("assumptions", bool(history["assumption_trend"]["latest_top_assumption_ids"])),
                    (
                        "external_actors",
                        history["external_actor_trend"]["runs_with_external_actor_assessment"] > 0,
                    ),
                    ("calibration", history["calibration_summary"]["total_observed_records"] > 0),
                )
                if enabled
            ],
        },
    }

