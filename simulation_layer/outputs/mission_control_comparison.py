"""Mission Control bundle comparison helpers."""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any

from ..contracts import Assumption

def build_mission_control_bundle_comparison(
    bundles: list[dict[str, Any]],
    *,
    baseline_simulation_id: str | None = None,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Build a compact cross-run comparison artifact from Mission Control bundles."""

    if len(bundles) < 2:
        raise ValueError("bundle comparison requires at least two Mission Control bundles")

    ordered_bundles = sorted(
        bundles,
        key=lambda item: (
            item.get("bundle_metadata", {}).get("result_evaluated_at") or "",
            item.get("bundle_metadata", {}).get("packet_created_at") or "",
            item.get("simulation_id") or "",
        ),
    )
    baseline = _select_baseline_bundle(ordered_bundles, baseline_simulation_id)
    latest = ordered_bundles[-1]

    favored_counts = Counter(bundle["compact_report"]["favored_scenario_id"] for bundle in ordered_bundles)
    confidence_values = [float(bundle["compact_report"]["overall_confidence"]) for bundle in ordered_bundles]

    baseline_confidence = float(baseline["compact_report"]["overall_confidence"])
    latest_confidence = float(latest["compact_report"]["overall_confidence"])
    baseline_observed_records = int(
        baseline["run_lineage_index"]["calibration_artifacts"]["observed_records"]
    )
    latest_observed_records = int(
        latest["run_lineage_index"]["calibration_artifacts"]["observed_records"]
    )
    assumption_delta_summary = build_high_sensitivity_assumption_delta_summary(
        baseline_bundle=baseline,
        latest_bundle=latest,
    )
    recommendation_delta_summary = build_recommendation_delta_summary(
        baseline_bundle=baseline,
        latest_bundle=latest,
    )
    risk_delta_summary = build_risk_delta_summary(
        baseline_bundle=baseline,
        latest_bundle=latest,
    )
    decision_anchor_delta_summary = build_decision_anchor_delta_summary(
        baseline_bundle=baseline,
        latest_bundle=latest,
    )
    missing_information_delta_summary = build_missing_information_delta_summary(
        baseline_bundle=baseline,
        latest_bundle=latest,
    )
    external_actor_delta_summary = build_external_actor_delta_summary(
        baseline_bundle=baseline,
        latest_bundle=latest,
    )

    return {
        "schema_version": "sim.v0.mission_control_bundle_comparison.1",
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat(),
        "bundle_count": len(ordered_bundles),
        "simulation_ids": [bundle["simulation_id"] for bundle in ordered_bundles],
        "baseline_simulation_id": baseline["simulation_id"],
        "baseline_primary_brief": baseline["primary_brief"],
        "latest_primary_brief": latest["primary_brief"],
        "lineage_refs": [
            {
                "simulation_id": bundle["simulation_id"],
                "packet_lineage_id": bundle["lineage"]["packet_lineage_id"],
                "result_lineage_id": bundle["lineage"]["result_lineage_id"],
                "calibration_report_lineage_id": bundle["lineage"]["calibration_report_lineage_id"],
            }
            for bundle in ordered_bundles
        ],
        "favored_scenario_summary": {
            "baseline_favored_scenario_id": baseline["compact_report"]["favored_scenario_id"],
            "latest_favored_scenario_id": latest["compact_report"]["favored_scenario_id"],
            "changed": (
                baseline["compact_report"]["favored_scenario_id"]
                != latest["compact_report"]["favored_scenario_id"]
            ),
            "counts": [
                {"scenario_id": scenario_id, "count": count}
                for scenario_id, count in favored_counts.most_common()
            ],
        },
        "confidence_summary": {
            "baseline": round(baseline_confidence, 4),
            "latest": round(latest_confidence, 4),
            "min": round(min(confidence_values), 4),
            "max": round(max(confidence_values), 4),
            "average": round(sum(confidence_values) / len(confidence_values), 4),
            "delta_latest_vs_baseline": round(latest_confidence - baseline_confidence, 4),
        },
        "calibration_summary": {
            "bundles_with_calibration_follow_up": sum(
                1 for bundle in ordered_bundles if bundle.get("calibration_follow_up") is not None
            ),
            "bundles_with_calibration_report_lineage": sum(
                1
                for bundle in ordered_bundles
                if bundle["lineage"].get("calibration_report_lineage_id") is not None
            ),
            "observed_record_total": sum(
                int(bundle["run_lineage_index"]["calibration_artifacts"]["observed_records"])
                for bundle in ordered_bundles
            ),
            "observed_record_delta_latest_vs_baseline": latest_observed_records - baseline_observed_records,
        },
        "assumption_delta_summary": assumption_delta_summary,
        "recommendation_delta_summary": recommendation_delta_summary,
        "risk_delta_summary": risk_delta_summary,
        "decision_anchor_delta_summary": decision_anchor_delta_summary,
        "missing_information_delta_summary": missing_information_delta_summary,
        "external_actor_delta_summary": external_actor_delta_summary,
        "bundle_deltas": [
            {
                "simulation_id": bundle["simulation_id"],
                "evaluated_at": bundle["bundle_metadata"]["result_evaluated_at"],
                "favored_scenario_id": bundle["compact_report"]["favored_scenario_id"],
                "overall_confidence": bundle["compact_report"]["overall_confidence"],
                "confidence_delta_vs_baseline": round(
                    float(bundle["compact_report"]["overall_confidence"]) - baseline_confidence,
                    4,
                ),
                "observed_records": bundle["run_lineage_index"]["calibration_artifacts"]["observed_records"],
                "observed_records_delta_vs_baseline": (
                    int(bundle["run_lineage_index"]["calibration_artifacts"]["observed_records"])
                    - baseline_observed_records
                ),
                "calibration_report_lineage_id": bundle["lineage"]["calibration_report_lineage_id"],
                "high_sensitivity_assumption_count": bundle["assumption_summary"]["high_sensitivity_assumption_count"],
                "external_actor_count": bundle["external_actor_summary"]["unique_actor_count"],
            }
            for bundle in ordered_bundles
        ],
    }

def build_alternative_example_bundle(example_bundle: dict[str, Any]) -> dict[str, Any]:
    """Create a deterministic second bundle fixture for cross-run comparisons."""

    bundle = deepcopy(example_bundle)
    bundle["simulation_id"] = "sim_branch_compare_002"
    bundle["bundle_metadata"]["packet_created_at"] = "2026-04-22T09:45:00+07:00"
    bundle["bundle_metadata"]["result_evaluated_at"] = "2026-04-22T10:00:00+07:00"
    bundle["lineage"]["packet_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    bundle["lineage"]["result_lineage_id"] = "lineage.packet.sim_branch_compare_002.result"
    bundle["lineage"]["calibration_report_lineage_id"] = None
    bundle["artifact_inventory"]["has_calibration_report"] = False
    bundle["artifact_inventory"]["has_calibration_follow_up"] = False
    _mutate_alternative_bundle_assumption_summary(bundle)
    bundle["primary_brief"]["simulation_id"] = "sim_branch_compare_002"
    bundle["primary_brief"]["evaluated_at"] = "2026-04-22T10:00:00+07:00"
    bundle["primary_brief"]["lineage"]["source_packet_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    bundle["primary_brief"]["lineage"]["result_lineage_id"] = "lineage.packet.sim_branch_compare_002.result"
    bundle["primary_brief"]["brief"]["recommended_path"] = "scenario_service_first"
    bundle["primary_brief"]["brief"]["recommended_path_label"] = "Service-First"
    bundle["primary_brief"]["brief"]["why_it_wins"] = (
        "scenario_service_first leads because Learning Value is its strongest weighted advantage under the declared scoring framework."
    )
    bundle["primary_brief"]["brief"]["overall_confidence"] = 0.6111
    bundle["primary_brief"]["brief"]["confidence_label"] = "medium"
    bundle["primary_brief"]["brief"]["confidence_caveats"] = [
        "The favored scenario still rests on moderate confidence assumptions.",
        "The top-two scenarios are close enough that a small evidence update could change the ranking.",
    ]
    bundle["primary_brief"]["brief"]["missing_information"] = [
        "Evidence for 'Prospects will pay for a narrow high-touch offer before a product exists.' could materially change the ranking.",
        "Evidence for 'A narrow service offer can convert without brand trust.' could materially change the ranking.",
        "Evidence for 'A mixed path will not create too much coordination drag for the operator.' could materially change the ranking.",
    ]
    bundle["primary_brief"]["brief"]["decision_reversal_signals"] = list(
        bundle["primary_brief"]["brief"]["missing_information"]
    )
    bundle["primary_brief"]["brief"]["recommended_validation_step"] = {
        "name": "Validate Service-First weakest assumption",
        "description": "Run a narrow paid-offer test for the service-first path before expanding delivery.",
        "why_this_next": "This next step reduces uncertainty around whether a constrained service offer converts early demand.",
    }
    bundle["external_actor_summary"] = {
        "scenario_count_with_external_actor_assessment": 2,
        "unique_actor_count": 3,
        "unique_actor_ids": [
            "actor_buyer_segment_ops",
            "actor_competitor_suite",
            "actor_partner_channel",
        ],
        "favored_scenario_id": "scenario_service_first",
        "favored_primary_actor_ids": [
            "actor_buyer_segment_ops",
            "actor_partner_channel",
        ],
        "favored_primary_response_kinds": [
            "demand_proof",
            "open_distribution",
        ],
        "favored_primary_interaction_kinds": [
            "partner_alignment",
            "proof_pressure",
        ],
        "favored_relationship_edge_count": 2,
        "favored_support_edge_count": 1,
        "favored_pressure_edge_count": 1,
        "favored_highest_centrality_actor_ids": [
            "actor_buyer_segment_ops",
        ],
        "favored_relationship_kinds": [
            "allied",
            "dependent",
        ],
        "favored_competition_pressure": 3.2,
        "favored_adoption_friction": 2.7,
        "favored_ecosystem_support": 4.9,
        "favored_ecosystem_volatility": 4.4,
        "scenario_breakdown": [
            {
                "scenario_id": "scenario_service_first",
                "has_external_actor_assessment": True,
                "primary_actor_ids": ["actor_buyer_segment_ops", "actor_partner_channel"],
                "primary_response_kinds": ["demand_proof", "open_distribution"],
                "primary_interaction_kinds": ["partner_alignment", "proof_pressure"],
                "relationship_edge_count": 2,
                "support_edge_count": 1,
                "pressure_edge_count": 1,
                "highest_centrality_actor_ids": ["actor_buyer_segment_ops"],
                "relationship_kinds": ["allied", "dependent"],
                "competition_pressure": 3.2,
                "adoption_friction": 2.7,
                "ecosystem_support": 4.9,
                "ecosystem_volatility": 4.4,
            },
            {
                "scenario_id": "scenario_mixed_mode",
                "has_external_actor_assessment": True,
                "primary_actor_ids": ["actor_competitor_suite", "actor_buyer_segment_ops"],
                "primary_response_kinds": ["accelerate_competition", "demand_proof"],
                "primary_interaction_kinds": ["competitive_countermove", "proof_pressure"],
                "relationship_edge_count": 3,
                "support_edge_count": 1,
                "pressure_edge_count": 2,
                "highest_centrality_actor_ids": ["actor_buyer_segment_ops", "actor_competitor_suite"],
                "relationship_kinds": ["allied", "competitive", "observational"],
                "competition_pressure": 4.4,
                "adoption_friction": 3.5,
                "ecosystem_support": 3.1,
                "ecosystem_volatility": 5.6,
            },
            {
                "scenario_id": "scenario_tool_first",
                "has_external_actor_assessment": False,
                "primary_actor_ids": [],
                "primary_response_kinds": [],
                "primary_interaction_kinds": [],
                "relationship_edge_count": 0,
                "support_edge_count": 0,
                "pressure_edge_count": 0,
                "highest_centrality_actor_ids": [],
                "relationship_kinds": [],
                "competition_pressure": 0.0,
                "adoption_friction": 0.0,
                "ecosystem_support": 0.0,
                "ecosystem_volatility": 0.0,
            },
        ],
    }
    bundle["compact_report"]["simulation_id"] = "sim_branch_compare_002"
    bundle["compact_report"]["evaluated_at"] = "2026-04-22T10:00:00+07:00"
    bundle["compact_report"]["favored_scenario_id"] = "scenario_service_first"
    bundle["compact_report"]["ranking"] = [
        "scenario_service_first",
        "scenario_mixed_mode",
        "scenario_tool_first",
    ]
    bundle["compact_report"]["overall_confidence"] = 0.6111
    for item in bundle["compact_report"]["scenario_scoreboard"]:
        if item["scenario_id"] == "scenario_service_first":
            item["primary_external_actors"] = ["actor_buyer_segment_ops", "actor_partner_channel"]
            item["ecosystem_volatility"] = 4.4
            item["primary_actor_response_kinds"] = ["demand_proof", "open_distribution"]
        elif item["scenario_id"] == "scenario_mixed_mode":
            item["primary_external_actors"] = ["actor_competitor_suite", "actor_buyer_segment_ops"]
            item["ecosystem_volatility"] = 5.6
            item["primary_actor_response_kinds"] = ["accelerate_competition", "demand_proof"]
    bundle["compact_report"]["recommended_validation_step"]["name"] = "Validate Service-First weakest assumption"
    bundle["compact_report"]["recommended_validation_step"]["description"] = (
        "Run a narrow paid-offer test for the service-first path before expanding delivery."
    )
    bundle["compact_report"]["recommended_validation_step"]["why_this_next"] = (
        "This next step reduces uncertainty around whether a constrained service offer converts early demand."
    )
    bundle["decision_summary"]["simulation_id"] = "sim_branch_compare_002"
    bundle["decision_summary"]["evaluated_at"] = "2026-04-22T10:00:00+07:00"
    bundle["decision_summary"]["favored_scenario_id"] = "scenario_service_first"
    bundle["decision_summary"]["ranking"] = [
        "scenario_service_first",
        "scenario_mixed_mode",
        "scenario_tool_first",
    ]
    bundle["decision_summary"]["decision_summary"]["recommended_path"] = "scenario_service_first"
    bundle["decision_summary"]["decision_summary"]["overall_confidence"] = 0.6111
    bundle["decision_summary"]["role_interaction"] = {
        "primary_roles": ["strategist", "researcher", "operator"],
        "constrained_roles": ["operator"],
        "coordination_cost": 5.55,
        "throughput_pressure": 4.75,
        "review_bottleneck": "Review pressure is high, so operator-facing handoffs are likely to slow scenario throughput.",
    }
    bundle["decision_summary"]["external_actor_assessment"] = {
        "primary_actors": ["actor_buyer_segment_ops", "actor_partner_channel"],
        "competition_pressure": 3.2,
        "adoption_friction": 2.7,
        "ecosystem_support": 4.9,
        "ecosystem_volatility": 4.4,
        "actor_responses": [
            {
                "actor_id": "actor_buyer_segment_ops",
                "actor_label": "Operations Buyer Segment",
                "response_kind": "demand_proof",
                "effect_direction": "constraint",
                "response_timing": "immediate",
                "response_intensity": 5.4,
            },
            {
                "actor_id": "actor_partner_channel",
                "actor_label": "Potential Channel Partner",
                "response_kind": "open_distribution",
                "effect_direction": "support",
                "response_timing": "near_term",
                "response_intensity": 4.8,
            },
        ],
        "interaction_cycle_kinds": ["partner_alignment", "proof_pressure"],
        "relationship_edge_count": 2,
        "support_edge_count": 1,
        "pressure_edge_count": 1,
        "highest_centrality_actor_ids": ["actor_buyer_segment_ops"],
        "relationship_kinds": ["allied", "dependent"],
    }
    bundle["decision_summary"]["decision_anchors"]["strongest_criterion"] = {
        "criterion_id": "learning_value",
        "criterion_label": "Learning Value",
        "weighted_value": 1.67,
        "rationale": "Service-first can extract direct buyer language and objections quickly.",
    }
    bundle["decision_summary"]["decision_anchors"]["watch_criterion"] = {
        "criterion_id": "risk_exposure",
        "criterion_label": "Risk Exposure",
        "value": 3.9,
        "rationale": "If the offer fails to convert, the path loses both signal quality and operator capacity.",
    }
    bundle["decision_summary"]["recommended_validation_step"]["name"] = "Validate Service-First weakest assumption"
    bundle["decision_summary"]["recommended_validation_step"]["description"] = (
        "Run a narrow paid-offer test for the service-first path before expanding delivery."
    )
    bundle["decision_summary"]["recommended_validation_step"]["why_this_next"] = (
        "This next step reduces uncertainty around whether a constrained service offer converts early demand."
    )
    bundle["decision_summary"]["missing_information"] = [
        "Evidence for 'Prospects will pay for a narrow high-touch offer before a product exists.' could materially change the ranking.",
        "Evidence for 'A narrow service offer can convert without brand trust.' could materially change the ranking.",
        "Evidence for 'A mixed path will not create too much coordination drag for the operator.' could materially change the ranking.",
    ]
    bundle["risk_review"]["simulation_id"] = "sim_branch_compare_002"
    bundle["risk_review"]["evaluated_at"] = "2026-04-22T10:00:00+07:00"
    bundle["risk_review"]["confidence_band"]["overall_confidence"] = 0.6111
    bundle["risk_review"]["confidence_band"]["label"] = "medium"
    bundle["risk_review"]["global_watchpoints"] = [
        "Service delivery may overload operator attention before signal quality stabilizes.",
        "The service-first path depends on early offer conversion evidence.",
    ]
    for item in bundle["risk_review"]["scenario_risk_reviews"]:
        if item["scenario_id"] == "scenario_service_first":
            item["primary_roles"] = ["strategist", "researcher", "operator"]
            item["constrained_roles"] = ["operator"]
            item["coordination_cost"] = 5.55
            item["throughput_pressure"] = 4.75
            item["primary_external_actors"] = ["actor_buyer_segment_ops", "actor_partner_channel"]
            item["competition_pressure"] = 3.2
            item["adoption_friction"] = 2.7
            item["ecosystem_volatility"] = 4.4
            item["actor_responses"] = [
                {
                    "actor_id": "actor_buyer_segment_ops",
                    "actor_label": "Operations Buyer Segment",
                    "response_kind": "demand_proof",
                    "effect_direction": "constraint",
                    "response_timing": "immediate",
                    "response_intensity": 5.4,
                },
                {
                    "actor_id": "actor_partner_channel",
                    "actor_label": "Potential Channel Partner",
                    "response_kind": "open_distribution",
                    "effect_direction": "support",
                    "response_timing": "near_term",
                    "response_intensity": 4.8,
                },
            ]
            item["interaction_kinds"] = ["partner_alignment", "proof_pressure"]
            item["relationship_edge_count"] = 2
            item["support_edge_count"] = 1
            item["pressure_edge_count"] = 1
            item["highest_centrality_actor_ids"] = ["actor_buyer_segment_ops"]
            item["review_bottleneck"] = (
                "Review pressure is high, so operator-facing handoffs are likely to slow scenario throughput."
            )
            item["fragile_points"] = [
                "Offer quality depends on operator attention remaining available.",
                "Service delivery may crowd out structured learning time.",
            ]
            item["bottlenecks"] = [
                "Operator review remains the gating bottleneck.",
                "Converting demand requires repeated manual follow-up.",
            ]
            item["breaks_first"] = [
                "If buyers do not convert quickly, delivery effort will not justify the path.",
            ]
        elif item["scenario_id"] == "scenario_mixed_mode":
            item["primary_external_actors"] = ["actor_competitor_suite", "actor_buyer_segment_ops"]
            item["competition_pressure"] = 4.4
            item["adoption_friction"] = 3.5
            item["ecosystem_volatility"] = 5.6
            item["actor_responses"] = [
                {
                    "actor_id": "actor_competitor_suite",
                    "actor_label": "Incumbent Competitor Suite",
                    "response_kind": "accelerate_competition",
                    "effect_direction": "pressure",
                    "response_timing": "near_term",
                    "response_intensity": 6.2,
                },
                {
                    "actor_id": "actor_buyer_segment_ops",
                    "actor_label": "Operations Buyer Segment",
                    "response_kind": "demand_proof",
                    "effect_direction": "constraint",
                    "response_timing": "near_term",
                    "response_intensity": 5.1,
                },
            ]
            item["interaction_kinds"] = ["competitive_countermove", "proof_pressure"]
            item["relationship_edge_count"] = 3
            item["support_edge_count"] = 1
            item["pressure_edge_count"] = 2
            item["highest_centrality_actor_ids"] = ["actor_buyer_segment_ops", "actor_competitor_suite"]
        elif item["scenario_id"] == "scenario_tool_first":
            item["actor_responses"] = []
            item["interaction_kinds"] = []
            item["relationship_edge_count"] = 0
            item["support_edge_count"] = 0
            item["pressure_edge_count"] = 0
            item["highest_centrality_actor_ids"] = []
    bundle["calibration_follow_up"] = None
    bundle["run_lineage_index"]["simulation_id"] = "sim_branch_compare_002"
    bundle["run_lineage_index"]["packet_artifact"]["created_at"] = "2026-04-22T09:45:00+07:00"
    bundle["run_lineage_index"]["packet_artifact"]["lineage_id"] = "lineage.packet.sim_branch_compare_002"
    bundle["run_lineage_index"]["result_artifact"]["evaluated_at"] = "2026-04-22T10:00:00+07:00"
    bundle["run_lineage_index"]["result_artifact"]["favored_scenario_id"] = "scenario_service_first"
    bundle["run_lineage_index"]["result_artifact"]["overall_confidence"] = 0.6111
    bundle["run_lineage_index"]["result_artifact"]["confidence_label"] = "medium"
    bundle["run_lineage_index"]["result_artifact"]["lineage_id"] = "lineage.packet.sim_branch_compare_002.result"
    bundle["run_lineage_index"]["result_artifact"]["parent_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    bundle["run_lineage_index"]["result_artifact"]["source_packet_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    bundle["run_lineage_index"]["calibration_artifacts"]["report_available"] = False
    bundle["run_lineage_index"]["calibration_artifacts"]["report_generated_at"] = None
    bundle["run_lineage_index"]["calibration_artifacts"]["report_lineage_id"] = None
    bundle["run_lineage_index"]["calibration_artifacts"]["report_parent_lineage_id"] = None
    bundle["run_lineage_index"]["calibration_artifacts"]["observed_records"] = 1
    bundle["run_lineage_index"]["calibration_artifacts"]["status_counts"] = {"pending": 2, "observed": 1}
    bundle["run_lineage_index"]["external_actor_summary"] = {
        "has_external_actor_assessment": True,
        "scenario_count_with_external_actor_assessment": 2,
        "unique_actor_count": 3,
        "unique_actor_ids": [
            "actor_buyer_segment_ops",
            "actor_competitor_suite",
            "actor_partner_channel",
        ],
        "favored_scenario_id": "scenario_service_first",
        "favored_primary_actor_ids": ["actor_buyer_segment_ops", "actor_partner_channel"],
        "favored_primary_response_kinds": ["demand_proof", "open_distribution"],
        "favored_primary_interaction_kinds": ["partner_alignment", "proof_pressure"],
        "favored_relationship_edge_count": 2,
        "favored_support_edge_count": 1,
        "favored_pressure_edge_count": 1,
        "favored_highest_centrality_actor_ids": ["actor_buyer_segment_ops"],
        "favored_competition_pressure": 3.2,
        "favored_adoption_friction": 2.7,
        "favored_ecosystem_support": 4.9,
        "favored_ecosystem_volatility": 4.4,
        "scenario_breakdown": [
            {
                "scenario_id": "scenario_service_first",
                "has_external_actor_assessment": True,
                "primary_actor_ids": ["actor_buyer_segment_ops", "actor_partner_channel"],
                "primary_response_kinds": ["demand_proof", "open_distribution"],
                "primary_interaction_kinds": ["partner_alignment", "proof_pressure"],
                "relationship_edge_count": 2,
                "support_edge_count": 1,
                "pressure_edge_count": 1,
                "highest_centrality_actor_ids": ["actor_buyer_segment_ops"],
            },
            {
                "scenario_id": "scenario_mixed_mode",
                "has_external_actor_assessment": True,
                "primary_actor_ids": ["actor_competitor_suite", "actor_buyer_segment_ops"],
                "primary_response_kinds": ["accelerate_competition", "demand_proof"],
                "primary_interaction_kinds": ["competitive_countermove", "proof_pressure"],
                "relationship_edge_count": 3,
                "support_edge_count": 1,
                "pressure_edge_count": 2,
                "highest_centrality_actor_ids": ["actor_buyer_segment_ops", "actor_competitor_suite"],
            },
            {
                "scenario_id": "scenario_tool_first",
                "has_external_actor_assessment": False,
                "primary_actor_ids": [],
                "primary_response_kinds": [],
                "primary_interaction_kinds": [],
                "relationship_edge_count": 0,
                "support_edge_count": 0,
                "pressure_edge_count": 0,
                "highest_centrality_actor_ids": [],
            },
        ],
    }
    bundle["run_lineage_index"]["scenario_ranking"] = [
        "scenario_service_first",
        "scenario_mixed_mode",
        "scenario_tool_first",
    ]
    bundle["run_lineage_index"]["lineage_chain"]["packet_lineage_id"] = "lineage.packet.sim_branch_compare_002"
    bundle["run_lineage_index"]["lineage_chain"]["result_lineage_id"] = "lineage.packet.sim_branch_compare_002.result"
    bundle["run_lineage_index"]["lineage_chain"]["calibration_report_lineage_id"] = None
    return bundle

def build_high_sensitivity_assumption_delta_summary(
    *,
    baseline_bundle: dict[str, Any],
    latest_bundle: dict[str, Any],
) -> dict[str, Any]:
    """Compare high-sensitivity assumptions using only bundle-contained summaries."""

    baseline_entries = _assumption_entry_map(baseline_bundle)
    latest_entries = _assumption_entry_map(latest_bundle)

    added_keys = sorted(set(latest_entries) - set(baseline_entries))
    removed_keys = sorted(set(baseline_entries) - set(latest_entries))
    shared_keys = sorted(set(baseline_entries) & set(latest_entries))

    confidence_shifts = []
    for key in shared_keys:
        baseline_entry = baseline_entries[key]
        latest_entry = latest_entries[key]
        confidence_delta = round(float(latest_entry["confidence"]) - float(baseline_entry["confidence"]), 4)
        if confidence_delta == 0.0:
            continue
        confidence_shifts.append(
            {
                "assumption_key": key,
                "scope": latest_entry["scope"],
                "scenario_id": latest_entry["scenario_id"],
                "statement": latest_entry["statement"],
                "baseline_confidence": baseline_entry["confidence"],
                "latest_confidence": latest_entry["confidence"],
                "confidence_delta": confidence_delta,
            }
        )

    return {
        "baseline_high_sensitivity_assumption_count": baseline_bundle["assumption_summary"][
            "high_sensitivity_assumption_count"
        ],
        "latest_high_sensitivity_assumption_count": latest_bundle["assumption_summary"][
            "high_sensitivity_assumption_count"
        ],
        "added_high_sensitivity_assumptions": [latest_entries[key] for key in added_keys],
        "removed_high_sensitivity_assumptions": [baseline_entries[key] for key in removed_keys],
        "confidence_shifts": confidence_shifts,
    }

def build_recommendation_delta_summary(
    *,
    baseline_bundle: dict[str, Any],
    latest_bundle: dict[str, Any],
) -> dict[str, Any]:
    """Compare recommended validation steps using bundle-contained reports only."""

    baseline_step = baseline_bundle["compact_report"]["recommended_validation_step"]
    latest_step = latest_bundle["compact_report"]["recommended_validation_step"]

    name_changed = baseline_step["name"] != latest_step["name"]
    description_changed = baseline_step["description"] != latest_step["description"]
    rationale_changed = baseline_step["why_this_next"] != latest_step["why_this_next"]

    return {
        "baseline_recommendation": {
            "name": baseline_step["name"],
            "description": baseline_step["description"],
            "why_this_next": baseline_step["why_this_next"],
        },
        "latest_recommendation": {
            "name": latest_step["name"],
            "description": latest_step["description"],
            "why_this_next": latest_step["why_this_next"],
        },
        "changed": name_changed or description_changed or rationale_changed,
        "change_axes": [
            axis
            for axis, changed in (
                ("name", name_changed),
                ("description", description_changed),
                ("why_this_next", rationale_changed),
            )
            if changed
        ],
    }

def build_risk_delta_summary(
    *,
    baseline_bundle: dict[str, Any],
    latest_bundle: dict[str, Any],
) -> dict[str, Any]:
    """Compare compact risk-review changes using bundle-contained views only."""

    baseline_watchpoints = sorted(set(baseline_bundle["risk_review"]["global_watchpoints"]))
    latest_watchpoints = sorted(set(latest_bundle["risk_review"]["global_watchpoints"]))

    baseline_concentrations = _scenario_risk_concentration_map(baseline_bundle)
    latest_concentrations = _scenario_risk_concentration_map(latest_bundle)
    all_scenarios = sorted(set(baseline_concentrations) | set(latest_concentrations))

    concentration_deltas = []
    for scenario_id in all_scenarios:
        baseline_value = baseline_concentrations.get(scenario_id, 0)
        latest_value = latest_concentrations.get(scenario_id, 0)
        concentration_deltas.append(
            {
                "scenario_id": scenario_id,
                "baseline_risk_concentration": baseline_value,
                "latest_risk_concentration": latest_value,
                "risk_concentration_delta": latest_value - baseline_value,
            }
        )

    return {
        "baseline_highest_risk_scenario_id": _highest_risk_scenario_id(baseline_concentrations),
        "latest_highest_risk_scenario_id": _highest_risk_scenario_id(latest_concentrations),
        "added_global_watchpoints": sorted(set(latest_watchpoints) - set(baseline_watchpoints)),
        "removed_global_watchpoints": sorted(set(baseline_watchpoints) - set(latest_watchpoints)),
        "scenario_risk_concentration_deltas": concentration_deltas,
        "changed": (
            baseline_watchpoints != latest_watchpoints
            or any(item["risk_concentration_delta"] != 0 for item in concentration_deltas)
        ),
    }

def build_decision_anchor_delta_summary(
    *,
    baseline_bundle: dict[str, Any],
    latest_bundle: dict[str, Any],
) -> dict[str, Any]:
    """Compare strongest/watch decision anchors using bundle-contained decision summaries."""

    baseline_anchors = baseline_bundle["decision_summary"]["decision_anchors"]
    latest_anchors = latest_bundle["decision_summary"]["decision_anchors"]

    baseline_strongest = baseline_anchors["strongest_criterion"]
    latest_strongest = latest_anchors["strongest_criterion"]
    baseline_watch = baseline_anchors["watch_criterion"]
    latest_watch = latest_anchors["watch_criterion"]

    strongest_changed = (
        baseline_strongest["criterion_id"] != latest_strongest["criterion_id"]
        or baseline_strongest["criterion_label"] != latest_strongest["criterion_label"]
    )
    watch_changed = (
        baseline_watch["criterion_id"] != latest_watch["criterion_id"]
        or baseline_watch["criterion_label"] != latest_watch["criterion_label"]
    )

    return {
        "baseline_strongest_criterion": {
            "criterion_id": baseline_strongest["criterion_id"],
            "criterion_label": baseline_strongest["criterion_label"],
        },
        "latest_strongest_criterion": {
            "criterion_id": latest_strongest["criterion_id"],
            "criterion_label": latest_strongest["criterion_label"],
        },
        "baseline_watch_criterion": {
            "criterion_id": baseline_watch["criterion_id"],
            "criterion_label": baseline_watch["criterion_label"],
        },
        "latest_watch_criterion": {
            "criterion_id": latest_watch["criterion_id"],
            "criterion_label": latest_watch["criterion_label"],
        },
        "strongest_criterion_changed": strongest_changed,
        "watch_criterion_changed": watch_changed,
        "changed": strongest_changed or watch_changed,
    }

def build_missing_information_delta_summary(
    *,
    baseline_bundle: dict[str, Any],
    latest_bundle: dict[str, Any],
) -> dict[str, Any]:
    """Compare decision-summary missing-information lists across bundles."""

    baseline_items = sorted(set(baseline_bundle["decision_summary"]["missing_information"]))
    latest_items = sorted(set(latest_bundle["decision_summary"]["missing_information"]))

    return {
        "baseline_missing_information_count": len(baseline_items),
        "latest_missing_information_count": len(latest_items),
        "added_missing_information": sorted(set(latest_items) - set(baseline_items)),
        "removed_missing_information": sorted(set(baseline_items) - set(latest_items)),
        "changed": baseline_items != latest_items,
    }

def build_external_actor_delta_summary(
    *,
    baseline_bundle: dict[str, Any],
    latest_bundle: dict[str, Any],
) -> dict[str, Any]:
    """Compare compact external actor summaries across bundles."""

    baseline_summary = baseline_bundle["external_actor_summary"]
    latest_summary = latest_bundle["external_actor_summary"]
    baseline_actor_ids = sorted(set(baseline_summary["unique_actor_ids"]))
    latest_actor_ids = sorted(set(latest_summary["unique_actor_ids"]))

    return {
        "baseline_unique_actor_count": baseline_summary["unique_actor_count"],
        "latest_unique_actor_count": latest_summary["unique_actor_count"],
        "added_actor_ids": sorted(set(latest_actor_ids) - set(baseline_actor_ids)),
        "removed_actor_ids": sorted(set(baseline_actor_ids) - set(latest_actor_ids)),
        "favored_competition_pressure_delta": round(
            float(latest_summary["favored_competition_pressure"])
            - float(baseline_summary["favored_competition_pressure"]),
            4,
        ),
        "favored_adoption_friction_delta": round(
            float(latest_summary["favored_adoption_friction"])
            - float(baseline_summary["favored_adoption_friction"]),
            4,
        ),
        "favored_ecosystem_support_delta": round(
            float(latest_summary["favored_ecosystem_support"])
            - float(baseline_summary["favored_ecosystem_support"]),
            4,
        ),
        "favored_ecosystem_volatility_delta": round(
            float(latest_summary["favored_ecosystem_volatility"])
            - float(baseline_summary["favored_ecosystem_volatility"]),
            4,
        ),
        "changed": (
            baseline_actor_ids != latest_actor_ids
            or baseline_summary["favored_competition_pressure"] != latest_summary["favored_competition_pressure"]
            or baseline_summary["favored_adoption_friction"] != latest_summary["favored_adoption_friction"]
            or baseline_summary["favored_ecosystem_support"] != latest_summary["favored_ecosystem_support"]
            or baseline_summary["favored_ecosystem_volatility"] != latest_summary["favored_ecosystem_volatility"]
        ),
    }

def _select_baseline_bundle(
    bundles: list[dict[str, Any]],
    baseline_simulation_id: str | None,
) -> dict[str, Any]:
    if baseline_simulation_id is None:
        return bundles[0]
    for bundle in bundles:
        if bundle.get("simulation_id") == baseline_simulation_id:
            return bundle
    raise ValueError("baseline_simulation_id must match one of the compared bundles")

def _assumption_entry(
    assumption: Assumption,
    *,
    scope: str,
    scenario_id: str | None,
) -> dict[str, Any]:
    return {
        "assumption_key": f"{scope}:{scenario_id or 'shared'}:{assumption.assumption_id}",
        "assumption_id": assumption.assumption_id,
        "scope": scope,
        "scenario_id": scenario_id,
        "statement": assumption.statement,
        "type": assumption.type,
        "confidence": round(float(assumption.confidence), 4),
        "sensitivity": assumption.sensitivity,
        "source_type": assumption.source_type,
    }

def _assumption_entry_map(bundle: dict[str, Any]) -> dict[str, dict[str, Any]]:
    entries = bundle["assumption_summary"]["high_sensitivity_assumptions"]
    return {entry["assumption_key"]: entry for entry in entries}

def _scenario_risk_concentration_map(bundle: dict[str, Any]) -> dict[str, int]:
    risk_reviews = bundle["risk_review"]["scenario_risk_reviews"]
    return {
        item["scenario_id"]: (
            len(item["breaks_first"])
            + len(item["uncertainties"])
            + len(item["lock_in_risks"])
            + len(item["operator_attention_dependencies"])
            + len(item["fragile_points"])
            + len(item["bottlenecks"])
        )
        for item in risk_reviews
    }

def _highest_risk_scenario_id(concentrations: dict[str, int]) -> str | None:
    if not concentrations:
        return None
    return max(
        concentrations.items(),
        key=lambda item: (item[1], item[0]),
    )[0]

def _mutate_alternative_bundle_assumption_summary(bundle: dict[str, Any]) -> None:
    summary = bundle["assumption_summary"]
    high_sensitivity = summary["high_sensitivity_assumptions"]

    for entry in high_sensitivity:
        if entry["assumption_key"] == "shared:shared:shared_2":
            entry["confidence"] = 0.66
        if entry["assumption_key"] == "scenario:scenario_service_first:a1":
            entry["confidence"] = 0.58

    high_sensitivity.append(
        {
            "assumption_key": "scenario:scenario_service_first:a3",
            "assumption_id": "a3",
            "scope": "scenario",
            "scenario_id": "scenario_service_first",
            "statement": "A narrow service offer can convert without brand trust.",
            "type": "market",
            "confidence": 0.58,
            "sensitivity": "high",
            "source_type": "operator_judgment",
        }
    )
    summary["high_sensitivity_assumption_count"] = len(high_sensitivity)
    for item in summary["scenario_breakdown"]:
        if item["scenario_id"] == "scenario_service_first":
            item["high_sensitivity_assumption_count"] += 1

