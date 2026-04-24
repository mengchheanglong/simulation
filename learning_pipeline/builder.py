"""Deterministic builder for learning update proposals."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from collections import Counter

from .contracts import (
    ConfigPatchProposal,
    CounterfactualReplaySummary,
    LearningUpdateProposal,
    ProposalInputRefs,
    ProposedChange,
)


def build_learning_update_proposal(
    calibration_history: dict[str, Any],
    scoring_config: dict[str, Any],
    decision_review_policy: dict[str, Any],
    *,
    counterfactual_replay_corpus: dict[str, Any] | None = None,
    generated_at: str | None = None,
    calibration_history_ref: str | None = None,
    scoring_config_ref: str | None = None,
    decision_review_policy_ref: str | None = None,
    counterfactual_replay_ref: str | None = None,
) -> LearningUpdateProposal:
    """Build a reviewable learning proposal from accumulated calibration history."""

    latest_readiness_status = str(calibration_history["readiness_summary"]["latest_status"])
    score_error_direction = str(
        calibration_history["metric_trends"]["mean_absolute_score_error_summary"]["direction"]
    )
    top_patterns = [item["pattern"] for item in calibration_history.get("recurring_pattern_totals", [])[:3]]

    status = _proposal_status(latest_readiness_status, score_error_direction)
    scoring_patch = _build_scoring_config_patch(calibration_history, scoring_config, status)
    replay_summary = _build_counterfactual_replay_summary(counterfactual_replay_corpus)
    review_policy_patch = _build_decision_review_policy_patch(
        calibration_history,
        decision_review_policy,
        status,
        replay_summary,
    )

    proposal = LearningUpdateProposal(
        schema_version="learn.v0.update_proposal.1",
        generated_at=generated_at or datetime.now(timezone.utc).isoformat(),
        status=status,
        latest_readiness_status=latest_readiness_status,
        learning_priorities=list(calibration_history["learning_priorities"][:3]),
        source_inputs=ProposalInputRefs(
            calibration_history_ref=calibration_history_ref,
            scoring_config_ref=scoring_config_ref,
            decision_review_policy_ref=decision_review_policy_ref,
            counterfactual_replay_ref=counterfactual_replay_ref,
        ),
        counterfactual_replay_summary=replay_summary,
        scoring_config_patch=scoring_patch,
        decision_review_policy_patch=review_policy_patch,
        notes=[
            f"Latest calibration readiness is '{latest_readiness_status}'.",
            f"Mean absolute score error trend is '{score_error_direction}'.",
            (
                f"Top recurring pattern is '{top_patterns[0]}'."
                if top_patterns
                else "No recurring patterns were available in the calibration history."
            ),
            (
                f"Counterfactual replay cases analyzed: {replay_summary.case_count}."
                if replay_summary is not None
                else "No counterfactual replay corpus was supplied."
            ),
        ],
    )
    proposal.validate()
    return proposal


def build_learning_update_artifacts(
    calibration_history: dict[str, Any],
    scoring_config: dict[str, Any],
    decision_review_policy: dict[str, Any],
    **kwargs: Any,
) -> dict[str, dict[str, Any]]:
    proposal_ref = kwargs.pop("proposal_ref", None)
    proposal = build_learning_update_proposal(
        calibration_history,
        scoring_config,
        decision_review_policy,
        **kwargs,
    )
    return {
        "learning_update_proposal.json": proposal.to_dict(),
        "scoring_config_patch.json": proposal.scoring_config_patch.to_dict(),
        "decision_review_policy_patch.json": proposal.decision_review_policy_patch.to_dict(),
        "learning_run_state.json": build_learning_run_state(
            proposal=proposal.to_dict(),
            proposal_ref=proposal_ref,
        ),
    }


def _proposal_status(latest_readiness_status: str, score_error_direction: str) -> str:
    if latest_readiness_status == "needs_attention" or score_error_direction == "increasing":
        return "review_required"
    if latest_readiness_status == "watch":
        return "watch"
    return "stable"


def _build_scoring_config_patch(
    calibration_history: dict[str, Any],
    scoring_config: dict[str, Any],
    status: str,
) -> ConfigPatchProposal:
    patterns = [item["pattern"] for item in calibration_history.get("recurring_pattern_totals", [])]
    changes: list[ProposedChange] = []
    reasons: list[str] = []

    if "sensitivity:high" in patterns:
        reasons.append("High-sensitivity assumptions are recurring in calibration misses.")
        changes.append(
            ProposedChange(
                config_path="weights.learning_high_sensitivity_bonus",
                action="review",
                suggested_direction="increase",
                current_value=_get_nested_value(scoring_config, "weights.learning_high_sensitivity_bonus"),
                rationale="Increase pressure to prefer scenarios that reduce high-sensitivity uncertainty sooner.",
            )
        )
        changes.append(
            ProposedChange(
                config_path="weights.risk_high_sensitivity_penalty",
                action="review",
                suggested_direction="increase",
                current_value=_get_nested_value(scoring_config, "weights.risk_high_sensitivity_penalty"),
                rationale="Recurring high-sensitivity misses suggest stronger downside weighting may be warranted.",
            )
        )
    if any(pattern.startswith("type:market") for pattern in patterns):
        reasons.append("Market assumptions dominate the accumulated calibration miss pattern totals.")
        changes.append(
            ProposedChange(
                config_path="keywords.learning",
                action="inspect",
                suggested_direction="inspect",
                current_value=_get_nested_value(scoring_config, "keywords.learning"),
                rationale="Inspect whether market-learning behaviors are being recognized broadly enough in scoring.",
            )
        )

    return ConfigPatchProposal(
        schema_version="learn.v0.config_patch.1",
        target_config="branch_scoring_config",
        status="proposed" if changes else "no_change",
        urgency=_urgency_from_status(status),
        reasons=reasons or ["No scoring config change is proposed from the current learning signal."],
        proposed_changes=changes,
    )


def _build_decision_review_policy_patch(
    calibration_history: dict[str, Any],
    decision_review_policy: dict[str, Any],
    status: str,
    replay_summary: CounterfactualReplaySummary | None,
) -> ConfigPatchProposal:
    changes: list[ProposedChange] = []
    reasons: list[str] = []
    patterns = [item["pattern"] for item in calibration_history.get("recurring_pattern_totals", [])]
    score_direction = calibration_history["metric_trends"]["mean_absolute_score_error_summary"]["direction"]

    if score_direction == "increasing":
        reasons.append("Score error is worsening across the accumulated calibration history.")
        changes.append(
            ProposedChange(
                config_path="confidence.medium",
                action="tighten",
                suggested_direction="decrease",
                current_value=_get_nested_value(decision_review_policy, "confidence.medium"),
                rationale="Trigger operator review sooner while score error is trending in the wrong direction.",
            )
        )
    if any(pattern.startswith("type:market") for pattern in patterns):
        reasons.append("Market-driven calibration misses suggest assumption changes should trigger review earlier.")
        changes.append(
            ProposedChange(
                config_path="assumptions.medium_total_changes",
                action="tighten",
                suggested_direction="decrease",
                current_value=_get_nested_value(decision_review_policy, "assumptions.medium_total_changes"),
                rationale="Lower the threshold for assumption-driven review while market misses remain persistent.",
            )
        )
    if any(pattern.startswith("actor_response:timing_mismatch") for pattern in patterns):
        reasons.append("Actor-response timing mismatch remains visible in the learning history.")
        changes.append(
            ProposedChange(
                config_path="external_actors.medium_metric_delta",
                action="tighten",
                suggested_direction="decrease",
                current_value=_get_nested_value(decision_review_policy, "external_actors.medium_metric_delta"),
                rationale="Escalate external-actor review sooner when timing mismatch keeps appearing.",
            )
        )
    if replay_summary is not None and replay_summary.favored_path_change_count > 0:
        reasons.append("Counterfactual replay includes favored-path reversals across compared cases.")
        changes.append(
            ProposedChange(
                config_path="confidence.medium",
                action="tighten",
                suggested_direction="decrease",
                current_value=_get_nested_value(decision_review_policy, "confidence.medium"),
                rationale="Lower medium-confidence tolerance when replay cases frequently flip the favored path.",
            )
        )

    return ConfigPatchProposal(
        schema_version="learn.v0.config_patch.1",
        target_config="decision_review_policy",
        status="proposed" if changes else "no_change",
        urgency=_urgency_from_status(status),
        reasons=reasons or ["No decision review policy change is proposed from the current learning signal."],
        proposed_changes=changes,
    )


def _urgency_from_status(status: str) -> str:
    return {
        "stable": "low",
        "watch": "medium",
        "review_required": "high",
    }[status]


def _get_nested_value(payload: dict[str, Any], dotted_path: str) -> object:
    current: object = payload
    for part in dotted_path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(part)
    return current


def build_learning_run_state(
    *,
    proposal: dict[str, Any],
    proposal_ref: str | None,
) -> dict[str, Any]:
    return {
        "schema_version": "learn.v0.run_state.1",
        "status": proposal["status"],
        "latest_readiness_status": proposal["latest_readiness_status"],
        "proposal_ref": proposal_ref,
        "output_files": [
            "learning_update_proposal.json",
            "scoring_config_patch.json",
            "decision_review_policy_patch.json",
        ],
        "summary": {
            "learning_priority_count": len(proposal["learning_priorities"]),
            "has_counterfactual_replay": proposal.get("counterfactual_replay_summary") is not None,
            "scoring_patch_status": proposal["scoring_config_patch"]["status"],
            "decision_review_policy_patch_status": proposal["decision_review_policy_patch"]["status"],
        },
    }


def _build_counterfactual_replay_summary(
    counterfactual_replay_corpus: dict[str, Any] | None,
) -> CounterfactualReplaySummary | None:
    if counterfactual_replay_corpus is None:
        return None
    cases = list(counterfactual_replay_corpus.get("replay_cases", []))
    changed_sections = Counter(
        section
        for case in cases
        for section in case.get("changed_sections", [])
    )
    learning_signals = Counter(
        case.get("learning_priority")
        for case in cases
        if case.get("learning_priority")
    )
    return CounterfactualReplaySummary(
        case_count=len(cases),
        favored_path_change_count=sum(1 for case in cases if case.get("favored_path_changed")),
        top_changed_sections=[item for item, _ in changed_sections.most_common(3)],
        top_learning_signals=[item for item, _ in learning_signals.most_common(3)],
    )
