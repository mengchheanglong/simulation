"""Example observed outcomes and calibration artifacts."""

from __future__ import annotations

from copy import deepcopy

from ..calibration.analysis import build_calibration_history_view, build_calibration_report
from ..calibration import build_pending_calibration_records, update_calibration_records
from ..contracts import ObservedActorResponseSignal, ObservedOutcome
from .framework_examples import EXAMPLE_HISTORY_GENERATED_AT, EXAMPLE_REPORT_GENERATED_AT
from .packet_examples import build_example_simulation_result

def build_example_observed_outcomes() -> list[ObservedOutcome]:
    outcomes = [
        ObservedOutcome(
            schema_version="sim.v0.observed_outcome.1",
            simulation_id="sim_branch_compare_001",
            scenario_id="scenario_mixed_mode",
            observed_at="2026-05-20T10:30:00+07:00",
            outcome_status="observed",
            actual_outcome_summary={
                "realized_score": 6.1,
                "evidence_strength": 0.62,
                "observed_upside": [
                    "Buyer conversations produced useful pricing and workflow signal.",
                    "The mixed path preserved enough flexibility to adjust the next test.",
                ],
                "observed_downside": [
                    "Coordination drag was real, though not fatal.",
                ],
            },
            actor_response_signals=[],
            observation_notes=[
                "Mixed mode generated usable signal faster than expected.",
            ],
            source_observation_ref="observation:mixed_mode:2026-05-20",
        ),
        ObservedOutcome(
            schema_version="sim.v0.observed_outcome.1",
            simulation_id="sim_branch_compare_001",
            scenario_id="scenario_service_first",
            observed_at="2026-05-20T10:30:00+07:00",
            outcome_status="partial",
            actual_outcome_summary={
                "realized_score": 4.4,
                "evidence_strength": 0.48,
                "observed_upside": [
                    "A narrow service offer clarified buyer language.",
                ],
                "observed_downside": [
                    "Operator burden remained high.",
                    "The offer did not convert as strongly as hoped.",
                ],
            },
            actor_response_signals=[],
            observation_notes=[
                "Service-first produced insight but strained operator capacity.",
            ],
            source_observation_ref="observation:service_first:2026-05-20",
        ),
        ObservedOutcome(
            schema_version="sim.v0.observed_outcome.1",
            simulation_id="sim_branch_compare_001",
            scenario_id="scenario_tool_first",
            observed_at="2026-05-20T10:30:00+07:00",
            outcome_status="invalidated",
            actual_outcome_summary={
                "realized_score": 2.9,
                "evidence_strength": 0.31,
                "observed_upside": [
                    "Prototype clarified one reusable workflow step.",
                ],
                "observed_downside": [
                    "Adoption was weaker than expected.",
                    "The team did not reach a strong market signal before drag accumulated.",
                ],
            },
            actor_response_signals=[],
            observation_notes=[
                "Tool-first underperformed and should not be treated as the default next path.",
            ],
            source_observation_ref="observation:tool_first:2026-05-20",
        ),
    ]
    for outcome in outcomes:
        outcome.validate()
    return outcomes

def build_example_external_actor_observed_outcomes() -> list[ObservedOutcome]:
    outcomes = [
        ObservedOutcome(
            schema_version="sim.v0.observed_outcome.1",
            simulation_id="sim_branch_compare_001",
            scenario_id="scenario_mixed_mode",
            observed_at="2026-05-20T10:30:00+07:00",
            outcome_status="observed",
            actual_outcome_summary={
                "realized_score": 6.0,
                "evidence_strength": 0.61,
                "observed_upside": [
                    "Partner conversations accelerated access to a narrower pilot channel.",
                ],
                "observed_downside": [
                    "Buyers still demanded more proof before broader rollout.",
                ],
            },
            actor_response_signals=[
                ObservedActorResponseSignal(
                    actor_id="actor_buyer_segment_ops",
                    observed_response_kind="demand_proof",
                    observed_timing="near_term",
                    observed_intensity=5.2,
                    notes=["Buyer group asked for clearer evidence before expansion."],
                ),
                ObservedActorResponseSignal(
                    actor_id="actor_partner_channel",
                    observed_response_kind="open_distribution",
                    observed_timing="delayed",
                    observed_intensity=4.3,
                    notes=["Partner support appeared after value became visible."],
                ),
            ],
            observation_notes=[
                "Mixed mode produced actor signals that were directionally close to the simulation.",
            ],
            source_observation_ref="observation:mixed_mode:external_actor:2026-05-20",
        ),
        ObservedOutcome(
            schema_version="sim.v0.observed_outcome.1",
            simulation_id="sim_branch_compare_001",
            scenario_id="scenario_service_first",
            observed_at="2026-05-20T10:30:00+07:00",
            outcome_status="partial",
            actual_outcome_summary={
                "realized_score": 4.6,
                "evidence_strength": 0.49,
                "observed_upside": [
                    "Buyer segment reacted quickly to a narrower service offer.",
                ],
                "observed_downside": [
                    "Proof demands arrived sooner than the team expected.",
                ],
            },
            actor_response_signals=[
                ObservedActorResponseSignal(
                    actor_id="actor_buyer_segment_ops",
                    observed_response_kind="demand_proof",
                    observed_timing="immediate",
                    observed_intensity=5.6,
                    notes=["Buyer pressure showed up almost immediately in calls."],
                ),
            ],
            observation_notes=[
                "Service-first surfaced actor response timing faster than expected.",
            ],
            source_observation_ref="observation:service_first:external_actor:2026-05-20",
        ),
        ObservedOutcome(
            schema_version="sim.v0.observed_outcome.1",
            simulation_id="sim_branch_compare_001",
            scenario_id="scenario_tool_first",
            observed_at="2026-05-20T10:30:00+07:00",
            outcome_status="invalidated",
            actual_outcome_summary={
                "realized_score": 2.8,
                "evidence_strength": 0.29,
                "observed_upside": [
                    "The prototype still clarified one repeatable step.",
                ],
                "observed_downside": [
                    "A competitor reacted quickly once the workflow angle became visible.",
                ],
            },
            actor_response_signals=[
                ObservedActorResponseSignal(
                    actor_id="actor_competitor_suite",
                    observed_response_kind="accelerate_competition",
                    observed_timing="immediate",
                    observed_intensity=7.4,
                    notes=["Competitor pressure arrived faster and harder than expected."],
                ),
            ],
            observation_notes=[
                "Tool-first drew external competitive pressure before the team established clear proof.",
            ],
            source_observation_ref="observation:tool_first:external_actor:2026-05-20",
        ),
    ]
    for outcome in outcomes:
        outcome.validate()
    return outcomes

def update_example_calibration_records():
    return update_calibration_records(
        build_pending_calibration_records(build_example_simulation_result()),
        build_example_observed_outcomes(),
    )

def build_example_calibration_report():
    return build_calibration_report(
        update_example_calibration_records(),
        generated_at=EXAMPLE_REPORT_GENERATED_AT,
    )

def build_example_alternative_calibration_report():
    report = deepcopy(build_example_calibration_report())
    report["generated_at"] = EXAMPLE_HISTORY_GENERATED_AT
    report["lineage"]["lineage_id"] = "calibration_report.sim_branch_compare_002"
    report["lineage"]["source_ref"] = "sim_branch_compare_002"
    report["lineage"]["source_result_lineage_ids"] = ["lineage.packet.sim_branch_compare_002.result"]
    report["metrics"]["mean_absolute_score_error"] = 0.8124
    report["metrics"]["mean_absolute_evidence_gap"] = 0.2011
    report["metrics"]["observed_actor_response_records"] = 2
    report["metrics"]["actor_response_kind_match_rate"] = 0.75
    report["metrics"]["actor_response_timing_match_rate"] = 0.5
    report["metrics"]["mean_actor_response_intensity_gap"] = 0.95
    report["calibration_readiness"] = {
        "status": "watch",
        "observed_coverage": 1.0,
        "actor_response_coverage": 0.6667,
        "reasons": [
            "Calibration is usable, but still benefits from more observed outcomes before broad reuse.",
        ],
    }
    report["mismatch_breakdown"]["score_mismatch"]["mean_absolute_error"] = 0.8124
    report["mismatch_breakdown"]["score_mismatch"]["worst_scenarios"] = [
        {"scenario_id": "scenario_service_first", "absolute_error": 1.1022},
        {"scenario_id": "scenario_tool_first", "absolute_error": 0.9214},
    ]
    report["mismatch_breakdown"]["evidence_mismatch"]["mean_absolute_gap"] = 0.2011
    report["mismatch_breakdown"]["evidence_mismatch"]["worst_scenarios"] = [
        {"scenario_id": "scenario_tool_first", "absolute_gap": 0.3021},
        {"scenario_id": "scenario_service_first", "absolute_gap": 0.1885},
    ]
    report["mismatch_breakdown"]["actor_response_mismatch"] = {
        "observed_records": 2,
        "mean_kind_match_rate": 0.75,
        "mean_timing_match_rate": 0.5,
        "mean_intensity_gap": 0.95,
        "worst_scenarios": [
            {
                "scenario_id": "scenario_tool_first",
                "kind_match_rate": 0.5,
                "timing_match_rate": 0.0,
                "mean_intensity_gap": 1.4,
            },
            {
                "scenario_id": "scenario_mixed_mode",
                "kind_match_rate": 1.0,
                "timing_match_rate": 1.0,
                "mean_intensity_gap": 0.5,
            },
        ],
    }
    report["recurring_miss_patterns"] = [
        {"pattern": "type:market", "count": 2},
        {"pattern": "actor_response:timing_mismatch", "count": 1},
    ]
    report["recommendations"] = [
        "Increase direct market testing when market assumptions dominate calibration misses.",
        "Re-check timing assumptions for external actor reactions before treating timing forecasts as stable.",
    ]
    report["best_calibrated_scenarios"] = [
        {
            "scenario_id": "scenario_mixed_mode",
            "outcome_status": "observed",
            "score_delta": -0.3124,
            "evidence_delta": -0.0811,
        }
    ]
    report["worst_calibrated_scenarios"] = [
        {
            "scenario_id": "scenario_tool_first",
            "outcome_status": "partial",
            "score_delta": -1.1022,
            "evidence_delta": -0.3021,
        }
    ]
    return report

def build_example_calibration_history_view():
    return build_calibration_history_view(
        [
            build_example_calibration_report(),
            build_example_alternative_calibration_report(),
        ],
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
    )


def build_example_calibration_pilot_scorecard():
    return {
        "schema_version": "sim.v0.calibration_pilot_scorecard.1",
        "pilot_id": "pilot_research_path_apr_2026",
        "decision_domain": "Next-step market validation for research-driven business paths",
        "time_window": {
            "start_date": "2026-04-21",
            "end_date": "2026-05-20",
        },
        "pilot_targets": {
            "target_decision_count": 8,
            "actual_decision_count": 3,
            "target_completed_run_rate": 0.8,
            "target_operator_clarity_rate": 0.65,
            "target_validation_step_usage_rate": 0.6,
        },
        "run_summaries": [
            {
                "simulation_id": "sim_branch_compare_001",
                "decision_label": "Choose the next path to test for an early market signal",
                "packet_mode": "minimal",
                "operator_brief_used": True,
                "observed_outcome_recorded": True,
                "calibration_report_ready": True,
            },
            {
                "simulation_id": "sim_branch_compare_002",
                "decision_label": "Re-evaluate service-first versus mixed mode after early buyer signal",
                "packet_mode": "minimal",
                "operator_brief_used": True,
                "observed_outcome_recorded": True,
                "calibration_report_ready": True,
            },
            {
                "simulation_id": "sim_branch_compare_003",
                "decision_label": "Decide whether to test a narrower offer before expanding prototype work",
                "packet_mode": "full",
                "operator_brief_used": True,
                "observed_outcome_recorded": False,
                "calibration_report_ready": False,
            },
        ],
        "usability_metrics": {
            "completed_run_rate": 0.6667,
            "median_packet_authoring_minutes": 18.0,
            "operator_clarity_improved_rate": 0.6667,
            "validation_step_usage_rate": 0.6667,
        },
        "calibration_context": {
            "latest_readiness_status": "watch",
            "top_learning_priorities": [
                "Increase direct market testing when market assumptions dominate calibration misses.",
                "Re-check timing assumptions for external actor reactions before treating timing forecasts as stable.",
            ],
            "top_recurring_patterns": [
                "type:market",
                "actor_response:timing_mismatch",
            ],
        },
        "proof_of_usefulness": {
            "completed_run_rate_met": False,
            "operator_clarity_rate_met": True,
            "validation_step_usage_rate_met": True,
            "pilot_is_useful": True,
        },
        "recommended_next_bottleneck": {
            "category": "packet_authoring",
            "rationale": "The pilot produced useful decisions, but completed-run rate is still below target and the main friction is getting clean packets authored consistently.",
        },
        "notes": [
            "Operator brief usage was consistent across all pilot decisions.",
            "The next bottleneck is packet authoring discipline, not simulation depth.",
        ],
    }

