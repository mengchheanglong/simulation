"""Contracts for the adjacent Execution Integration Layer."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from simulation_layer.contracts import ObservedOutcome


def _require_text(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")


def _require_iso_timestamp(value: str, field_name: str) -> None:
    _require_text(value, field_name)
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a valid ISO timestamp") from exc


@dataclass(slots=True)
class ApprovalRecord:
    approved_by: str
    approval_reason: str
    approved_at: str
    source_review_ref: str | None = None

    def validate(self) -> None:
        _require_text(self.approved_by, "approved_by")
        _require_text(self.approval_reason, "approval_reason")
        _require_text(self.approved_at, "approved_at")
        if self.source_review_ref is not None:
            _require_text(self.source_review_ref, "source_review_ref")

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "approved_by": self.approved_by,
            "approval_reason": self.approval_reason,
            "approved_at": self.approved_at,
            "source_review_ref": self.source_review_ref,
        }


@dataclass(slots=True)
class ExecutionIntent:
    intent_kind: str
    scenario_id: str
    validation_step_name: str
    validation_step_description: str
    why_this_next: str
    destination_system: str
    execution_mode: str
    requested_by: str | None = None

    def validate(self) -> None:
        _require_text(self.intent_kind, "intent_kind")
        _require_text(self.scenario_id, "scenario_id")
        _require_text(self.validation_step_name, "validation_step_name")
        _require_text(self.validation_step_description, "validation_step_description")
        _require_text(self.why_this_next, "why_this_next")
        _require_text(self.destination_system, "destination_system")
        if self.execution_mode not in {"manual_handoff", "queued_request"}:
            raise ValueError("execution_mode must be 'manual_handoff' or 'queued_request'")
        if self.requested_by is not None:
            _require_text(self.requested_by, "requested_by")

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "intent_kind": self.intent_kind,
            "scenario_id": self.scenario_id,
            "validation_step_name": self.validation_step_name,
            "validation_step_description": self.validation_step_description,
            "why_this_next": self.why_this_next,
            "destination_system": self.destination_system,
            "execution_mode": self.execution_mode,
            "requested_by": self.requested_by,
        }


@dataclass(slots=True)
class SourceArtifactRefs:
    source_bundle_ref: str | None
    source_bundle_schema_version: str
    packet_lineage_id: str
    result_lineage_id: str
    decision_review_ref: str | None = None
    decision_review_posture: str | None = None

    def validate(self) -> None:
        _require_text(self.source_bundle_schema_version, "source_bundle_schema_version")
        _require_text(self.packet_lineage_id, "packet_lineage_id")
        _require_text(self.result_lineage_id, "result_lineage_id")
        if self.source_bundle_ref is not None:
            _require_text(self.source_bundle_ref, "source_bundle_ref")
        if self.decision_review_ref is not None:
            _require_text(self.decision_review_ref, "decision_review_ref")
        if self.decision_review_posture is not None:
            _require_text(self.decision_review_posture, "decision_review_posture")

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "source_bundle_ref": self.source_bundle_ref,
            "source_bundle_schema_version": self.source_bundle_schema_version,
            "packet_lineage_id": self.packet_lineage_id,
            "result_lineage_id": self.result_lineage_id,
            "decision_review_ref": self.decision_review_ref,
            "decision_review_posture": self.decision_review_posture,
        }


@dataclass(slots=True)
class ExecutionProposal:
    schema_version: str
    generated_at: str
    simulation_id: str
    goal_id: str
    favored_scenario_id: str
    decision_reason: str
    status: str
    approval: ApprovalRecord
    execution_intent: ExecutionIntent
    source_artifacts: SourceArtifactRefs

    def validate(self) -> None:
        _require_text(self.schema_version, "schema_version")
        _require_text(self.generated_at, "generated_at")
        _require_text(self.simulation_id, "simulation_id")
        _require_text(self.goal_id, "goal_id")
        _require_text(self.favored_scenario_id, "favored_scenario_id")
        _require_text(self.decision_reason, "decision_reason")
        if self.status not in {"proposed", "approved_for_handoff", "handed_off"}:
            raise ValueError("status must be 'proposed', 'approved_for_handoff', or 'handed_off'")
        self.approval.validate()
        self.execution_intent.validate()
        self.source_artifacts.validate()

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "schema_version": self.schema_version,
            "generated_at": self.generated_at,
            "simulation_id": self.simulation_id,
            "goal_id": self.goal_id,
            "favored_scenario_id": self.favored_scenario_id,
            "decision_reason": self.decision_reason,
            "status": self.status,
            "approval": self.approval.to_dict(),
            "execution_intent": self.execution_intent.to_dict(),
            "source_artifacts": self.source_artifacts.to_dict(),
        }


@dataclass(slots=True)
class ExecutionOutcomeSourceRefs:
    source_proposal_ref: str | None
    source_bundle_ref: str | None
    packet_lineage_id: str
    result_lineage_id: str
    decision_review_ref: str | None = None
    approval_source_review_ref: str | None = None

    def validate(self) -> None:
        if self.source_proposal_ref is not None:
            _require_text(self.source_proposal_ref, "source_proposal_ref")
        if self.source_bundle_ref is not None:
            _require_text(self.source_bundle_ref, "source_bundle_ref")
        _require_text(self.packet_lineage_id, "packet_lineage_id")
        _require_text(self.result_lineage_id, "result_lineage_id")
        if self.decision_review_ref is not None:
            _require_text(self.decision_review_ref, "decision_review_ref")
        if self.approval_source_review_ref is not None:
            _require_text(self.approval_source_review_ref, "approval_source_review_ref")

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "source_proposal_ref": self.source_proposal_ref,
            "source_bundle_ref": self.source_bundle_ref,
            "packet_lineage_id": self.packet_lineage_id,
            "result_lineage_id": self.result_lineage_id,
            "decision_review_ref": self.decision_review_ref,
            "approval_source_review_ref": self.approval_source_review_ref,
        }


@dataclass(slots=True)
class ExecutionOutcomeHandoff:
    schema_version: str
    generated_at: str
    simulation_id: str
    goal_id: str
    scenario_id: str
    observed_at: str
    outcome_status: str
    execution_completion_status: str
    validation_step_name: str
    destination_system: str
    source_artifacts: ExecutionOutcomeSourceRefs
    observed_outcome_seed: ObservedOutcome

    def validate(self) -> None:
        _require_text(self.schema_version, "schema_version")
        _require_iso_timestamp(self.generated_at, "generated_at")
        _require_text(self.simulation_id, "simulation_id")
        _require_text(self.goal_id, "goal_id")
        _require_text(self.scenario_id, "scenario_id")
        _require_iso_timestamp(self.observed_at, "observed_at")
        if self.outcome_status not in {"observed", "partial", "invalidated"}:
            raise ValueError("outcome_status must be 'observed', 'partial', or 'invalidated'")
        if self.execution_completion_status not in {"completed", "partial", "cancelled"}:
            raise ValueError(
                "execution_completion_status must be 'completed', 'partial', or 'cancelled'"
            )
        _require_text(self.validation_step_name, "validation_step_name")
        _require_text(self.destination_system, "destination_system")
        self.source_artifacts.validate()
        self.observed_outcome_seed.validate()
        if self.observed_outcome_seed.simulation_id != self.simulation_id:
            raise ValueError("observed_outcome_seed.simulation_id must match simulation_id")
        if self.observed_outcome_seed.scenario_id != self.scenario_id:
            raise ValueError("observed_outcome_seed.scenario_id must match scenario_id")
        if self.observed_outcome_seed.observed_at != self.observed_at:
            raise ValueError("observed_outcome_seed.observed_at must match observed_at")
        if self.observed_outcome_seed.outcome_status != self.outcome_status:
            raise ValueError("observed_outcome_seed.outcome_status must match outcome_status")

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "schema_version": self.schema_version,
            "generated_at": self.generated_at,
            "simulation_id": self.simulation_id,
            "goal_id": self.goal_id,
            "scenario_id": self.scenario_id,
            "observed_at": self.observed_at,
            "outcome_status": self.outcome_status,
            "execution_completion_status": self.execution_completion_status,
            "validation_step_name": self.validation_step_name,
            "destination_system": self.destination_system,
            "source_artifacts": self.source_artifacts.to_dict(),
            "observed_outcome_seed": self.observed_outcome_seed.to_dict(),
        }
