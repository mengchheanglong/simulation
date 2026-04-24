"""Contracts for reviewable learning proposals."""

from __future__ import annotations

from dataclasses import dataclass


def _require_text(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")


@dataclass(slots=True)
class ProposalInputRefs:
    calibration_history_ref: str | None
    scoring_config_ref: str | None
    decision_review_policy_ref: str | None
    counterfactual_replay_ref: str | None = None

    def validate(self) -> None:
        for field_name in (
            "calibration_history_ref",
            "scoring_config_ref",
            "decision_review_policy_ref",
            "counterfactual_replay_ref",
        ):
            value = getattr(self, field_name)
            if value is not None:
                _require_text(value, field_name)

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "calibration_history_ref": self.calibration_history_ref,
            "scoring_config_ref": self.scoring_config_ref,
            "decision_review_policy_ref": self.decision_review_policy_ref,
            "counterfactual_replay_ref": self.counterfactual_replay_ref,
        }


@dataclass(slots=True)
class CounterfactualReplaySummary:
    case_count: int
    favored_path_change_count: int
    top_changed_sections: list[str]
    top_learning_signals: list[str]

    def validate(self) -> None:
        if self.case_count < 0 or self.favored_path_change_count < 0:
            raise ValueError("counterfactual replay counts must be non-negative")
        if not isinstance(self.top_changed_sections, list):
            raise ValueError("top_changed_sections must be a list")
        if not isinstance(self.top_learning_signals, list):
            raise ValueError("top_learning_signals must be a list")
        for value in [*self.top_changed_sections, *self.top_learning_signals]:
            _require_text(value, "counterfactual replay summary entry")

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "case_count": self.case_count,
            "favored_path_change_count": self.favored_path_change_count,
            "top_changed_sections": list(self.top_changed_sections),
            "top_learning_signals": list(self.top_learning_signals),
        }


@dataclass(slots=True)
class ProposedChange:
    config_path: str
    action: str
    suggested_direction: str
    current_value: object
    rationale: str

    def validate(self) -> None:
        _require_text(self.config_path, "config_path")
        if self.action not in {"review", "tighten", "loosen", "inspect"}:
            raise ValueError("action must be 'review', 'tighten', 'loosen', or 'inspect'")
        if self.suggested_direction not in {"increase", "decrease", "inspect", "stabilize"}:
            raise ValueError(
                "suggested_direction must be 'increase', 'decrease', 'inspect', or 'stabilize'"
            )
        _require_text(self.rationale, "rationale")

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "config_path": self.config_path,
            "action": self.action,
            "suggested_direction": self.suggested_direction,
            "current_value": self.current_value,
            "rationale": self.rationale,
        }


@dataclass(slots=True)
class ConfigPatchProposal:
    schema_version: str
    target_config: str
    status: str
    urgency: str
    reasons: list[str]
    proposed_changes: list[ProposedChange]

    def validate(self) -> None:
        _require_text(self.schema_version, "schema_version")
        _require_text(self.target_config, "target_config")
        if self.status not in {"no_change", "proposed"}:
            raise ValueError("status must be 'no_change' or 'proposed'")
        if self.urgency not in {"low", "medium", "high"}:
            raise ValueError("urgency must be 'low', 'medium', or 'high'")
        if not isinstance(self.reasons, list) or not self.reasons:
            raise ValueError("reasons must be a non-empty list")
        for reason in self.reasons:
            _require_text(reason, "reasons[]")
        for change in self.proposed_changes:
            change.validate()

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "schema_version": self.schema_version,
            "target_config": self.target_config,
            "status": self.status,
            "urgency": self.urgency,
            "reasons": list(self.reasons),
            "proposed_changes": [change.to_dict() for change in self.proposed_changes],
        }


@dataclass(slots=True)
class LearningUpdateProposal:
    schema_version: str
    generated_at: str
    status: str
    latest_readiness_status: str
    learning_priorities: list[str]
    source_inputs: ProposalInputRefs
    counterfactual_replay_summary: CounterfactualReplaySummary | None
    scoring_config_patch: ConfigPatchProposal
    decision_review_policy_patch: ConfigPatchProposal
    notes: list[str]

    def validate(self) -> None:
        _require_text(self.schema_version, "schema_version")
        _require_text(self.generated_at, "generated_at")
        if self.status not in {"stable", "watch", "review_required"}:
            raise ValueError("status must be 'stable', 'watch', or 'review_required'")
        if self.latest_readiness_status not in {"ready", "watch", "needs_attention"}:
            raise ValueError("latest_readiness_status must be 'ready', 'watch', or 'needs_attention'")
        if not isinstance(self.learning_priorities, list) or not self.learning_priorities:
            raise ValueError("learning_priorities must be a non-empty list")
        for item in self.learning_priorities:
            _require_text(item, "learning_priorities[]")
        self.source_inputs.validate()
        if self.counterfactual_replay_summary is not None:
            self.counterfactual_replay_summary.validate()
        self.scoring_config_patch.validate()
        self.decision_review_policy_patch.validate()
        if not isinstance(self.notes, list) or not self.notes:
            raise ValueError("notes must be a non-empty list")
        for note in self.notes:
            _require_text(note, "notes[]")

    def to_dict(self) -> dict[str, object]:
        self.validate()
        return {
            "schema_version": self.schema_version,
            "generated_at": self.generated_at,
            "status": self.status,
            "latest_readiness_status": self.latest_readiness_status,
            "learning_priorities": list(self.learning_priorities),
            "source_inputs": self.source_inputs.to_dict(),
            "counterfactual_replay_summary": (
                self.counterfactual_replay_summary.to_dict()
                if self.counterfactual_replay_summary is not None
                else None
            ),
            "scoring_config_patch": self.scoring_config_patch.to_dict(),
            "decision_review_policy_patch": self.decision_review_policy_patch.to_dict(),
            "notes": list(self.notes),
        }
