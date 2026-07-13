"""Named scoring frameworks for the five-question builder and CLI.

This module exposes four Phase 1 named frameworks alongside a small
registry API. Each builder returns a fresh ``ScoringFramework`` instance so
callers cannot mutate shared state.

Public surface:
    - ``get_framework_names() -> tuple[str, ...]`` returns the registered
      identifiers in insertion order.
    - ``get_framework(name: str) -> ScoringFramework`` returns a freshly
      constructed framework or raises ``ValueError`` listing all valid
      names.
"""

from __future__ import annotations

from typing import Callable, Mapping

from ..contracts import Criterion, ScoreScale, ScoringFramework


def _build_lean_validation() -> ScoringFramework:
    return ScoringFramework(
        framework_id="lean_validation",
        criteria=[
            Criterion(
                criterion_id="progress",
                label="Expected Progress",
                description="Estimated movement toward the explicit goal.",
                weight=0.15,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="time_to_signal",
                label="Time to Signal",
                description="How quickly the scenario produces meaningful evidence.",
                weight=0.30,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="learning_value",
                label="Learning Value",
                description="How much uncertainty the scenario can reduce.",
                weight=0.30,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="reversibility",
                label="Reversibility",
                description="Ease of changing course after early evidence arrives.",
                weight=0.10,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="operator_load",
                label="Operator Load",
                description="Expected attention and review burden placed on the operator.",
                weight=0.05,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="risk_exposure",
                label="Risk Exposure",
                description="Aggregate downside and fragility exposure.",
                weight=0.10,
                direction="lower_is_better",
            ),
        ],
        aggregation_method="weighted_sum",
        confidence_method="assumption_weighted_confidence",
        score_scale=ScoreScale(min=0.0, max=10.0),
    )


def _build_enterprise_rollout() -> ScoringFramework:
    return ScoringFramework(
        framework_id="enterprise_rollout",
        criteria=[
            Criterion(
                criterion_id="progress",
                label="Expected Progress",
                description="Estimated movement toward the explicit goal.",
                weight=0.15,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="time_to_signal",
                label="Time to Signal",
                description="How quickly the scenario produces meaningful evidence.",
                weight=0.10,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="learning_value",
                label="Learning Value",
                description="How much uncertainty the scenario can reduce.",
                weight=0.10,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="reversibility",
                label="Reversibility",
                description="Ease of changing course after early evidence arrives.",
                weight=0.25,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="operator_load",
                label="Operator Load",
                description="Expected attention and review burden placed on the operator.",
                weight=0.10,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="risk_exposure",
                label="Risk Exposure",
                description="Aggregate downside and fragility exposure.",
                weight=0.30,
                direction="lower_is_better",
            ),
        ],
        aggregation_method="weighted_sum",
        confidence_method="assumption_weighted_confidence",
        score_scale=ScoreScale(min=0.0, max=10.0),
    )


def _build_research_priority() -> ScoringFramework:
    return ScoringFramework(
        framework_id="research_priority",
        criteria=[
            Criterion(
                criterion_id="progress",
                label="Expected Progress",
                description="Estimated movement toward the explicit goal.",
                weight=0.30,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="time_to_signal",
                label="Time to Signal",
                description="How quickly the scenario produces meaningful evidence.",
                weight=0.10,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="learning_value",
                label="Learning Value",
                description="How much uncertainty the scenario can reduce.",
                weight=0.30,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="reversibility",
                label="Reversibility",
                description="Ease of changing course after early evidence arrives.",
                weight=0.10,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="operator_load",
                label="Operator Load",
                description="Expected attention and review burden placed on the operator.",
                weight=0.05,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="risk_exposure",
                label="Risk Exposure",
                description="Aggregate downside and fragility exposure.",
                weight=0.15,
                direction="lower_is_better",
            ),
        ],
        aggregation_method="weighted_sum",
        confidence_method="assumption_weighted_confidence",
        score_scale=ScoreScale(min=0.0, max=10.0),
    )


def _build_hire_decision() -> ScoringFramework:
    return ScoringFramework(
        framework_id="hire_decision",
        criteria=[
            Criterion(
                criterion_id="progress",
                label="Expected Progress",
                description="Estimated movement toward the explicit goal.",
                weight=0.05,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="time_to_signal",
                label="Time to Signal",
                description="How quickly the scenario produces meaningful evidence.",
                weight=0.05,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="learning_value",
                label="Learning Value",
                description="How much uncertainty the scenario can reduce.",
                weight=0.05,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="reversibility",
                label="Reversibility",
                description="Ease of changing course after early evidence arrives.",
                weight=0.20,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="operator_load",
                label="Operator Load",
                description="Expected attention and review burden placed on the operator.",
                weight=0.05,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="risk_exposure",
                label="Risk Exposure",
                description="Aggregate downside and fragility exposure.",
                weight=0.30,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="team_fit_confidence",
                label="Team Fit Confidence",
                description=(
                    "Confidence that the candidate hire fits the team's "
                    "coordination and review patterns."
                ),
                weight=0.30,
                direction="higher_is_better",
            ),
        ],
        aggregation_method="weighted_sum",
        confidence_method="assumption_weighted_confidence",
        score_scale=ScoreScale(min=0.0, max=10.0),
    )


# Insertion order is the public ordering returned by ``get_framework_names``.
NAMED_FRAMEWORKS: Mapping[str, Callable[[], ScoringFramework]] = {
    "lean_validation": _build_lean_validation,
    "enterprise_rollout": _build_enterprise_rollout,
    "research_priority": _build_research_priority,
    "hire_decision": _build_hire_decision,
}


def get_framework_names() -> tuple[str, ...]:
    """Return the registered framework identifiers in insertion order."""

    return tuple(NAMED_FRAMEWORKS.keys())


def get_framework(name: str) -> ScoringFramework:
    """Return a freshly constructed ``ScoringFramework`` for ``name``.

    Raises:
        ValueError: when ``name`` is not a registered framework identifier.
            The message lists all registered names sorted alphabetically.
    """

    builder = NAMED_FRAMEWORKS.get(name)
    if builder is None:
        raise ValueError(
            f"Unknown framework {name!r}; expected one of {sorted(get_framework_names())}."
        )
    return builder()
