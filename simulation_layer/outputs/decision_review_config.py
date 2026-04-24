"""Explicit policy configuration for decision-change review artifacts."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class ConfidenceDeltaThresholds:
    low: float
    medium: float
    high: float


@dataclass(frozen=True, slots=True)
class AssumptionChangeThresholds:
    medium_total_changes: int
    high_total_changes: int


@dataclass(frozen=True, slots=True)
class MissingInformationThresholds:
    low_total_changes: int
    medium_total_changes: int


@dataclass(frozen=True, slots=True)
class CalibrationThresholds:
    medium_observed_record_delta: int
    high_observed_record_delta: int


@dataclass(frozen=True, slots=True)
class ExternalActorThresholds:
    medium_metric_delta: float
    high_metric_delta: float
    medium_actor_count_delta: int
    high_actor_count_delta: int


@dataclass(frozen=True, slots=True)
class RiskThresholds:
    high_watchpoint_change_count: int


@dataclass(frozen=True, slots=True)
class PosturePolicy:
    favored_path_changed: str
    high_severity: str
    medium_severity: str
    low_or_none: str


@dataclass(frozen=True, slots=True)
class PolicyMetadata:
    policy_id: str
    policy_version: str


@dataclass(frozen=True, slots=True)
class DecisionReviewPolicyConfig:
    metadata: PolicyMetadata
    confidence: ConfidenceDeltaThresholds
    assumptions: AssumptionChangeThresholds
    missing_information: MissingInformationThresholds
    calibration: CalibrationThresholds
    external_actors: ExternalActorThresholds
    risk: RiskThresholds
    posture: PosturePolicy


def build_default_decision_review_policy_config() -> DecisionReviewPolicyConfig:
    return DecisionReviewPolicyConfig(
        metadata=PolicyMetadata(
            policy_id="decision_review_policy_default",
            policy_version="sim.v0.decision_review_policy.1",
        ),
        confidence=ConfidenceDeltaThresholds(low=0.02, medium=0.06, high=0.12),
        assumptions=AssumptionChangeThresholds(medium_total_changes=1, high_total_changes=4),
        missing_information=MissingInformationThresholds(low_total_changes=1, medium_total_changes=3),
        calibration=CalibrationThresholds(medium_observed_record_delta=1, high_observed_record_delta=3),
        external_actors=ExternalActorThresholds(
            medium_metric_delta=0.01,
            high_metric_delta=2.0,
            medium_actor_count_delta=1,
            high_actor_count_delta=2,
        ),
        risk=RiskThresholds(high_watchpoint_change_count=2),
        posture=PosturePolicy(
            favored_path_changed="reconsider_favored_path",
            high_severity="review_now",
            medium_severity="watch_closely",
            low_or_none="stay_course",
        ),
    )


def decision_review_policy_to_dict(config: DecisionReviewPolicyConfig) -> dict[str, Any]:
    return asdict(config)


def decision_review_policy_from_dict(data: dict[str, Any]) -> DecisionReviewPolicyConfig:
    return DecisionReviewPolicyConfig(
        metadata=PolicyMetadata(**data["metadata"]),
        confidence=ConfidenceDeltaThresholds(**data["confidence"]),
        assumptions=AssumptionChangeThresholds(**data["assumptions"]),
        missing_information=MissingInformationThresholds(**data["missing_information"]),
        calibration=CalibrationThresholds(**data["calibration"]),
        external_actors=ExternalActorThresholds(**data["external_actors"]),
        risk=RiskThresholds(**data["risk"]),
        posture=PosturePolicy(**data["posture"]),
    )


def write_decision_review_policy(path: str | Path, config: DecisionReviewPolicyConfig) -> None:
    Path(path).write_text(
        json.dumps(decision_review_policy_to_dict(config), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_decision_review_policy(path: str | Path) -> DecisionReviewPolicyConfig:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Decision review policy JSON document must be an object")
    return decision_review_policy_from_dict(data)
