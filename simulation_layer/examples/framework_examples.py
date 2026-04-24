"""Framework and shared example constants."""

from __future__ import annotations

from ..contracts import Criterion, ScoreScale, ScoringFramework

EXAMPLE_RESULT_EVALUATED_AT = "2026-04-21T10:00:00+07:00"
EXAMPLE_REPORT_GENERATED_AT = "2026-05-20T11:00:00+07:00"
EXAMPLE_HISTORY_GENERATED_AT = "2026-05-20T11:05:00+07:00"

def build_default_framework() -> ScoringFramework:
    return ScoringFramework(
        framework_id="default_v0",
        criteria=[
            Criterion(
                criterion_id="progress",
                label="Expected Progress",
                description="Estimated movement toward the explicit goal.",
                weight=0.25,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="time_to_signal",
                label="Time to Signal",
                description="How quickly the scenario produces meaningful evidence.",
                weight=0.2,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="learning_value",
                label="Learning Value",
                description="How much uncertainty the scenario can reduce.",
                weight=0.2,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="reversibility",
                label="Reversibility",
                description="Ease of changing course after early evidence arrives.",
                weight=0.1,
                direction="higher_is_better",
            ),
            Criterion(
                criterion_id="operator_load",
                label="Operator Load",
                description="Expected attention and review burden placed on the operator.",
                weight=0.15,
                direction="lower_is_better",
            ),
            Criterion(
                criterion_id="risk_exposure",
                label="Risk Exposure",
                description="Aggregate downside and fragility exposure.",
                weight=0.1,
                direction="lower_is_better",
            ),
        ],
        aggregation_method="weighted_sum",
        confidence_method="assumption_weighted_confidence",
        score_scale=ScoreScale(min=0.0, max=10.0),
    )

