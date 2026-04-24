"""Builder for execution handoff proposals."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from simulation_layer.contracts import ObservedActorResponseSignal, ObservedOutcome

from .contracts import (
    ApprovalRecord,
    ExecutionIntent,
    ExecutionOutcomeHandoff,
    ExecutionOutcomeSourceRefs,
    ExecutionProposal,
    SourceArtifactRefs,
)


def build_execution_proposal(
    bundle: dict[str, Any],
    *,
    approved_by: str,
    approval_reason: str,
    destination_system: str,
    approved_at: str | None = None,
    generated_at: str | None = None,
    requested_by: str | None = None,
    execution_mode: str = "manual_handoff",
    source_bundle_ref: str | None = None,
    decision_review: dict[str, Any] | None = None,
    source_review_ref: str | None = None,
) -> ExecutionProposal:
    """Build an explicit execution proposal from an approved Mission Control bundle."""

    simulation_id = str(bundle["simulation_id"])
    goal_id = str(bundle["bundle_metadata"]["goal_id"])
    decision_summary = bundle["decision_summary"]
    recommended_step = decision_summary["recommended_validation_step"]
    favored_scenario_id = str(decision_summary["favored_scenario_id"])
    decision_reason = str(decision_summary["decision_summary"]["main_reason"])

    review_ref = source_review_ref
    review_posture = None
    if decision_review is not None:
        review_ref = review_ref or str(decision_review.get("latest_simulation_id") or simulation_id)
        review_posture = decision_review.get("operator_posture")

    proposal = ExecutionProposal(
        schema_version="exec.v0.proposal.1",
        generated_at=generated_at or datetime.now(timezone.utc).isoformat(),
        simulation_id=simulation_id,
        goal_id=goal_id,
        favored_scenario_id=favored_scenario_id,
        decision_reason=decision_reason,
        status="approved_for_handoff",
        approval=ApprovalRecord(
            approved_by=approved_by,
            approval_reason=approval_reason,
            approved_at=approved_at or datetime.now(timezone.utc).isoformat(),
            source_review_ref=review_ref,
        ),
        execution_intent=ExecutionIntent(
            intent_kind="validation_step_handoff",
            scenario_id=favored_scenario_id,
            validation_step_name=str(recommended_step["name"]),
            validation_step_description=str(recommended_step["description"]),
            why_this_next=str(recommended_step["why_this_next"]),
            destination_system=destination_system,
            execution_mode=execution_mode,
            requested_by=requested_by,
        ),
        source_artifacts=SourceArtifactRefs(
            source_bundle_ref=source_bundle_ref,
            source_bundle_schema_version=str(bundle["schema_version"]),
            packet_lineage_id=str(bundle["lineage"]["packet_lineage_id"]),
            result_lineage_id=str(bundle["lineage"]["result_lineage_id"]),
            decision_review_ref=review_ref,
            decision_review_posture=str(review_posture) if review_posture is not None else None,
        ),
    )
    proposal.validate()
    return proposal


def build_execution_outcome_handoff(
    proposal: dict[str, Any],
    *,
    realized_score: float,
    evidence_strength: float,
    observed_upside: list[str],
    observed_downside: list[str],
    observation_notes: list[str],
    outcome_status: str = "observed",
    actor_response_signals: list[ObservedActorResponseSignal] | None = None,
    observed_at: str | None = None,
    generated_at: str | None = None,
    source_observation_ref: str | None = None,
    source_proposal_ref: str | None = None,
    execution_completion_status: str | None = None,
) -> ExecutionOutcomeHandoff:
    """Build a reviewed execution outcome handoff from an execution proposal."""

    actual_observed_at = observed_at or datetime.now(timezone.utc).isoformat()
    completion_status = execution_completion_status or _default_completion_status(outcome_status)
    observed_outcome_seed = ObservedOutcome(
        schema_version="sim.v0.observed_outcome.1",
        simulation_id=str(proposal["simulation_id"]),
        scenario_id=str(proposal["favored_scenario_id"]),
        observed_at=actual_observed_at,
        outcome_status=outcome_status,
        actual_outcome_summary={
            "realized_score": round(float(realized_score), 4),
            "evidence_strength": round(float(evidence_strength), 4),
            "observed_upside": list(observed_upside),
            "observed_downside": list(observed_downside),
        },
        actor_response_signals=list(actor_response_signals or []),
        observation_notes=list(observation_notes),
        source_observation_ref=source_observation_ref,
    )

    handoff = ExecutionOutcomeHandoff(
        schema_version="exec.v0.outcome_handoff.1",
        generated_at=generated_at or datetime.now(timezone.utc).isoformat(),
        simulation_id=str(proposal["simulation_id"]),
        goal_id=str(proposal["goal_id"]),
        scenario_id=str(proposal["favored_scenario_id"]),
        observed_at=actual_observed_at,
        outcome_status=outcome_status,
        execution_completion_status=completion_status,
        validation_step_name=str(proposal["execution_intent"]["validation_step_name"]),
        destination_system=str(proposal["execution_intent"]["destination_system"]),
        source_artifacts=ExecutionOutcomeSourceRefs(
            source_proposal_ref=source_proposal_ref,
            source_bundle_ref=proposal["source_artifacts"].get("source_bundle_ref"),
            packet_lineage_id=str(proposal["source_artifacts"]["packet_lineage_id"]),
            result_lineage_id=str(proposal["source_artifacts"]["result_lineage_id"]),
            decision_review_ref=proposal["source_artifacts"].get("decision_review_ref"),
            approval_source_review_ref=proposal["approval"].get("source_review_ref"),
        ),
        observed_outcome_seed=observed_outcome_seed,
    )
    handoff.validate()
    return handoff


def build_execution_outcome_artifacts(
    proposal: dict[str, Any],
    **kwargs: Any,
) -> dict[str, dict[str, Any]]:
    handoff = build_execution_outcome_handoff(proposal, **kwargs)
    return {
        "execution_outcome_handoff.json": handoff.to_dict(),
        "observed_outcome_seed.json": handoff.observed_outcome_seed.to_dict(),
    }


def build_execution_run_state(
    *,
    proposal: dict[str, Any] | None = None,
    handoff: dict[str, Any] | None = None,
    proposal_ref: str | None = None,
    outcome_ref: str | None = None,
) -> dict[str, Any]:
    """Build a compact run-state manifest for execution integration flows."""

    base = handoff if handoff is not None else proposal
    if base is None:
        raise ValueError("proposal or handoff is required to build execution run state")

    status = "approved_for_handoff"
    output_files = ["execution_proposal.json"]
    destination_system = None
    validation_step_name = None
    if proposal is not None:
        destination_system = proposal["execution_intent"]["destination_system"]
        validation_step_name = proposal["execution_intent"]["validation_step_name"]
    if handoff is not None:
        status = "outcome_recorded"
        output_files = ["execution_outcome_handoff.json", "observed_outcome_seed.json"]
        destination_system = handoff["destination_system"]
        validation_step_name = handoff["validation_step_name"]

    return {
        "schema_version": "exec.v0.run_state.1",
        "simulation_id": base["simulation_id"],
        "goal_id": base["goal_id"],
        "scenario_id": base.get("scenario_id") or base.get("favored_scenario_id"),
        "status": status,
        "destination_system": destination_system,
        "validation_step_name": validation_step_name,
        "proposal_ref": proposal_ref,
        "outcome_ref": outcome_ref,
        "output_files": output_files,
        "summary": {
            "has_decision_review_ref": bool(
                (proposal or {}).get("source_artifacts", {}).get("decision_review_ref")
                or (handoff or {}).get("source_artifacts", {}).get("decision_review_ref")
            ),
            "outcome_status": handoff.get("outcome_status") if handoff is not None else None,
            "execution_completion_status": (
                handoff.get("execution_completion_status") if handoff is not None else None
            ),
        },
    }


def _default_completion_status(outcome_status: str) -> str:
    return {
        "observed": "completed",
        "partial": "partial",
        "invalidated": "cancelled",
    }[outcome_status]
