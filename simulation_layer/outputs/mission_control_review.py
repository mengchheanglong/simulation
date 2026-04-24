"""Mission Control decision review helpers."""

from __future__ import annotations

from typing import Any

from .decision_review_config import (
    DecisionReviewPolicyConfig,
    build_default_decision_review_policy_config,
)
from .mission_control_comparison import build_mission_control_bundle_comparison
from .mission_control_history import build_mission_control_history_view

def build_decision_change_review(
    bundles: list[dict[str, Any]],
    *,
    baseline_simulation_id: str | None = None,
    generated_at: str | None = None,
    config: DecisionReviewPolicyConfig | None = None,
    policy_source_ref: str | None = None,
    policy_source_kind: str | None = None,
) -> dict[str, Any]:
    """Build an operator-priority decision change review from Mission Control bundles."""

    policy = config or build_default_decision_review_policy_config()
    comparison = build_mission_control_bundle_comparison(
        bundles,
        baseline_simulation_id=baseline_simulation_id,
        generated_at=generated_at,
    )
    history = build_mission_control_history_view(
        bundles,
        generated_at=comparison["generated_at"],
    )

    material_changes = [
        _build_favored_path_material_change(comparison),
        _build_confidence_material_change(comparison, policy),
        _build_recommendation_material_change(comparison),
        _build_assumption_material_change(comparison, policy),
        _build_risk_material_change(comparison, policy),
        _build_missing_information_material_change(comparison, policy),
        _build_calibration_material_change(comparison, policy),
        _build_external_actor_material_change(comparison, policy),
    ]
    changed_categories = [item["category"] for item in material_changes if item["changed"]]
    overall_change_severity = _max_severity(item["severity"] for item in material_changes)
    review_focus = [
        item["category"]
        for item in sorted(
            material_changes,
            key=lambda item: (_severity_rank(item["severity"]), item["category"]),
            reverse=True,
        )
        if item["severity"] in {"high", "medium"}
    ]

    return {
        "schema_version": "sim.v0.decision_change_review.1",
        "generated_at": comparison["generated_at"],
        "baseline_simulation_id": comparison["baseline_simulation_id"],
        "latest_simulation_id": comparison["simulation_ids"][-1],
        "policy_reference": {
            "policy_id": policy.metadata.policy_id,
            "policy_version": policy.metadata.policy_version,
            "source_kind": policy_source_kind or "embedded_default",
            "source_ref": policy_source_ref,
        },
        "favored_path_changed": comparison["favored_scenario_summary"]["changed"],
        "overall_change_severity": overall_change_severity,
        "operator_posture": _select_operator_posture(
            favored_path_changed=comparison["favored_scenario_summary"]["changed"],
            overall_change_severity=overall_change_severity,
            config=policy,
        ),
        "baseline_primary_brief": comparison["baseline_primary_brief"],
        "latest_primary_brief": comparison["latest_primary_brief"],
        "changed_categories": changed_categories,
        "review_focus": review_focus,
        "baseline_snapshot": {
            "favored_scenario_id": comparison["favored_scenario_summary"]["baseline_favored_scenario_id"],
            "overall_confidence": comparison["confidence_summary"]["baseline"],
            "recommendation_name": comparison["recommendation_delta_summary"]["baseline_recommendation"]["name"],
        },
        "latest_snapshot": {
            "favored_scenario_id": comparison["favored_scenario_summary"]["latest_favored_scenario_id"],
            "overall_confidence": comparison["confidence_summary"]["latest"],
            "recommendation_name": comparison["recommendation_delta_summary"]["latest_recommendation"]["name"],
        },
        "history_context": {
            "bundle_count": history["bundle_count"],
            "confidence_average": history["confidence_summary"]["average"],
            "latest_top_assumption_ids": history["assumption_trend"]["latest_top_assumption_ids"],
            "latest_favored_actor_ids": history["external_actor_trend"]["latest_favored_actor_ids"],
        },
        "material_changes": material_changes,
    }

def _build_favored_path_material_change(comparison: dict[str, Any]) -> dict[str, Any]:
    changed = comparison["favored_scenario_summary"]["changed"]
    return {
        "category": "favored_path",
        "changed": changed,
        "severity": "high" if changed else "none",
        "summary": (
            f"Favored path changed from {comparison['favored_scenario_summary']['baseline_favored_scenario_id']} "
            f"to {comparison['favored_scenario_summary']['latest_favored_scenario_id']}."
            if changed
            else f"Favored path remains {comparison['favored_scenario_summary']['latest_favored_scenario_id']}."
        ),
    }

def _build_confidence_material_change(
    comparison: dict[str, Any],
    config: DecisionReviewPolicyConfig,
) -> dict[str, Any]:
    delta = abs(float(comparison["confidence_summary"]["delta_latest_vs_baseline"]))
    severity = _classify_numeric_delta(
        delta,
        low=config.confidence.low,
        medium=config.confidence.medium,
        high=config.confidence.high,
    )
    return {
        "category": "confidence",
        "changed": severity != "none",
        "severity": severity,
        "summary": (
            f"Confidence moved by {comparison['confidence_summary']['delta_latest_vs_baseline']:+.4f} "
            f"from {comparison['confidence_summary']['baseline']:.4f} to {comparison['confidence_summary']['latest']:.4f}."
        ),
    }

def _build_recommendation_material_change(comparison: dict[str, Any]) -> dict[str, Any]:
    changed = comparison["recommendation_delta_summary"]["changed"]
    axes = list(comparison["recommendation_delta_summary"]["change_axes"])
    return {
        "category": "recommendation",
        "changed": changed,
        "severity": "high" if changed else "none",
        "summary": (
            f"Recommended validation step changed across: {', '.join(axes)}."
            if changed
            else "Recommended validation step is unchanged."
        ),
    }

def _build_assumption_material_change(
    comparison: dict[str, Any],
    config: DecisionReviewPolicyConfig,
) -> dict[str, Any]:
    added_count = len(comparison["assumption_delta_summary"]["added_high_sensitivity_assumptions"])
    removed_count = len(comparison["assumption_delta_summary"]["removed_high_sensitivity_assumptions"])
    shift_count = len(comparison["assumption_delta_summary"]["confidence_shifts"])
    total_change = added_count + removed_count + shift_count
    severity = "none"
    if total_change >= config.assumptions.high_total_changes:
        severity = "high"
    elif total_change >= config.assumptions.medium_total_changes:
        severity = "medium"
    return {
        "category": "assumptions",
        "changed": total_change > 0,
        "severity": severity,
        "summary": (
            f"High-sensitivity assumptions changed by {added_count} additions, {removed_count} removals, "
            f"and {shift_count} confidence shifts."
        ),
    }

def _build_risk_material_change(
    comparison: dict[str, Any],
    config: DecisionReviewPolicyConfig,
) -> dict[str, Any]:
    changed = comparison["risk_delta_summary"]["changed"]
    watchpoint_changes = (
        len(comparison["risk_delta_summary"]["added_global_watchpoints"])
        + len(comparison["risk_delta_summary"]["removed_global_watchpoints"])
    )
    highest_risk_changed = (
        comparison["risk_delta_summary"]["baseline_highest_risk_scenario_id"]
        != comparison["risk_delta_summary"]["latest_highest_risk_scenario_id"]
    )
    severity = "none"
    if changed:
        severity = (
            "high"
            if highest_risk_changed or watchpoint_changes >= config.risk.high_watchpoint_change_count
            else "medium"
        )
    return {
        "category": "risk",
        "changed": changed,
        "severity": severity,
        "summary": (
            f"Risk surface changed; highest-risk scenario is now "
            f"{comparison['risk_delta_summary']['latest_highest_risk_scenario_id']}."
            if changed
            else "Risk surface is materially unchanged."
        ),
    }

def _build_missing_information_material_change(
    comparison: dict[str, Any],
    config: DecisionReviewPolicyConfig,
) -> dict[str, Any]:
    added_count = len(comparison["missing_information_delta_summary"]["added_missing_information"])
    removed_count = len(comparison["missing_information_delta_summary"]["removed_missing_information"])
    total_change = added_count + removed_count
    severity = "none"
    if total_change >= config.missing_information.medium_total_changes:
        severity = "medium"
    elif total_change >= config.missing_information.low_total_changes:
        severity = "low"
    return {
        "category": "missing_information",
        "changed": total_change > 0,
        "severity": severity,
        "summary": (
            f"Missing-information list changed by {added_count} additions and {removed_count} removals."
        ),
    }

def _build_calibration_material_change(
    comparison: dict[str, Any],
    config: DecisionReviewPolicyConfig,
) -> dict[str, Any]:
    delta = abs(int(comparison["calibration_summary"]["observed_record_delta_latest_vs_baseline"]))
    severity = "none"
    if delta >= config.calibration.high_observed_record_delta:
        severity = "high"
    elif delta >= config.calibration.medium_observed_record_delta:
        severity = "medium"
    return {
        "category": "calibration",
        "changed": delta > 0,
        "severity": severity,
        "summary": (
            f"Observed calibration record count moved by "
            f"{comparison['calibration_summary']['observed_record_delta_latest_vs_baseline']:+d}."
        ),
    }

def _build_external_actor_material_change(
    comparison: dict[str, Any],
    config: DecisionReviewPolicyConfig,
) -> dict[str, Any]:
    summary = comparison["external_actor_delta_summary"]
    metric_delta = max(
        abs(float(summary["favored_competition_pressure_delta"])),
        abs(float(summary["favored_adoption_friction_delta"])),
        abs(float(summary["favored_ecosystem_support_delta"])),
    )
    actor_count_delta = abs(int(summary["latest_unique_actor_count"]) - int(summary["baseline_unique_actor_count"]))
    severity = "none"
    if summary["changed"]:
        if (
            actor_count_delta >= config.external_actors.high_actor_count_delta
            or metric_delta >= config.external_actors.high_metric_delta
        ):
            severity = "high"
        elif (
            actor_count_delta >= config.external_actors.medium_actor_count_delta
            or metric_delta >= config.external_actors.medium_metric_delta
        ):
            severity = "medium"
    return {
        "category": "external_actors",
        "changed": summary["changed"],
        "severity": severity,
        "summary": (
            f"External actor surface changed by {actor_count_delta} actor-count delta; "
            f"largest favored-path metric shift is {metric_delta:.4f}."
        ),
    }

def _classify_numeric_delta(delta: float, *, low: float, medium: float, high: float) -> str:
    if delta >= high:
        return "high"
    if delta >= medium:
        return "medium"
    if delta >= low:
        return "low"
    return "none"

def _severity_rank(severity: str) -> int:
    return {"none": 0, "low": 1, "medium": 2, "high": 3}[severity]

def _max_severity(severities: Any) -> str:
    ordered = list(severities)
    if not ordered:
        return "none"
    return max(ordered, key=_severity_rank)

def _select_operator_posture(
    *,
    favored_path_changed: bool,
    overall_change_severity: str,
    config: DecisionReviewPolicyConfig,
) -> str:
    if favored_path_changed:
        return config.posture.favored_path_changed
    if overall_change_severity == "high":
        return config.posture.high_severity
    if overall_change_severity == "medium":
        return config.posture.medium_severity
    return config.posture.low_or_none

