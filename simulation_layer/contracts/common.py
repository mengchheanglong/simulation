"""Shared validation primitives and core common contracts."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


ALLOWED_SENSITIVITIES = {"low", "medium", "high"}
ALLOWED_DIRECTIONS = {"higher_is_better", "lower_is_better"}
ALLOWED_CALIBRATION_STATUSES = {"pending", "observed", "partial", "invalidated"}
ALLOWED_OBSERVED_OUTCOME_STATUSES = {"observed", "partial", "invalidated"}
ALLOWED_LOAD_LEVELS = {"low", "medium", "high"}
ALLOWED_COORDINATION_MODES = {"independent", "collaborative", "review_heavy"}
ALLOWED_ENV_IMPACT_LEVELS = {"low", "medium", "high"}
ALLOWED_SHADOW_BRANCH_KINDS = {"early_signal", "assumption_failure"}
ALLOWED_EXTERNAL_ACTOR_TYPES = {"competitor", "buyer_group", "partner", "regulator", "platform"}
ALLOWED_EXTERNAL_ACTOR_STANCES = {"supportive", "neutral", "competitive", "constraining"}
ALLOWED_PHASE_ADAPTATION_STATUSES = {"none", "applied", "capped"}
ALLOWED_ACTOR_RESPONSE_KINDS = {
    "accelerate_competition",
    "copy_positioning",
    "demand_proof",
    "open_distribution",
    "watch_and_wait",
}
ALLOWED_ACTOR_RESPONSE_TIMINGS = {"immediate", "near_term", "delayed"}
ALLOWED_ACTOR_INTERACTION_KINDS = {
    "competitive_countermove",
    "partner_alignment",
    "proof_pressure",
    "signal_amplification",
    "watcher_follow_on",
}
ALLOWED_ACTOR_RELATIONSHIP_KINDS = {"allied", "competitive", "dependent", "observational"}
ALLOWED_ACTOR_RELATIONSHIP_EFFECTS = {"support", "pressure", "constraint", "neutral"}

def _is_non_empty_string(value: str) -> bool:
    return isinstance(value, str) and value.strip() != ""

def _require_non_empty_string(field_name: str, value: str) -> None:
    if not _is_non_empty_string(value):
        raise ValueError(f"{field_name} must be a non-empty string")

def _require_non_empty_list(field_name: str, value: list[Any]) -> None:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field_name} must be a non-empty list")

def _validate_iso_timestamp(field_name: str, value: str | None, *, allow_null: bool = False) -> None:
    if value is None:
        if allow_null:
            return
        raise ValueError(f"{field_name} must be an ISO timestamp string")
    _require_non_empty_string(field_name, value)
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a valid ISO timestamp") from exc

def _clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))

@dataclass(slots=True)
class LineageRecord:
    lineage_id: str
    parent_lineage_id: str | None = None
    source_kind: str | None = None
    source_ref: str | None = None

    def validate(self) -> None:
        _require_non_empty_string("lineage_id", self.lineage_id)
        if self.parent_lineage_id is not None:
            _require_non_empty_string("parent_lineage_id", self.parent_lineage_id)
        if self.source_kind is not None:
            _require_non_empty_string("source_kind", self.source_kind)
        if self.source_ref is not None:
            _require_non_empty_string("source_ref", self.source_ref)

@dataclass(slots=True)
class Assumption:
    assumption_id: str
    statement: str
    type: str
    confidence: float
    sensitivity: str
    source_ref: str | None = None
    source_type: str | None = None

    def validate(self) -> None:
        _require_non_empty_string("assumption_id", self.assumption_id)
        _require_non_empty_string("statement", self.statement)
        _require_non_empty_string("type", self.type)
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("assumption confidence must be between 0.0 and 1.0")
        if self.sensitivity not in ALLOWED_SENSITIVITIES:
            raise ValueError(f"sensitivity must be one of {sorted(ALLOWED_SENSITIVITIES)}")
        if self.source_ref is not None:
            _require_non_empty_string("source_ref", self.source_ref)
        if self.source_type is not None:
            _require_non_empty_string("source_type", self.source_type)

__all__ = [
    'ALLOWED_SENSITIVITIES',
    'ALLOWED_DIRECTIONS',
    'ALLOWED_CALIBRATION_STATUSES',
    'ALLOWED_OBSERVED_OUTCOME_STATUSES',
    'ALLOWED_LOAD_LEVELS',
    'ALLOWED_COORDINATION_MODES',
    'ALLOWED_ENV_IMPACT_LEVELS',
    'ALLOWED_SHADOW_BRANCH_KINDS',
    'ALLOWED_EXTERNAL_ACTOR_TYPES',
    'ALLOWED_EXTERNAL_ACTOR_STANCES',
    'ALLOWED_PHASE_ADAPTATION_STATUSES',
    'ALLOWED_ACTOR_RESPONSE_KINDS',
    'ALLOWED_ACTOR_RESPONSE_TIMINGS',
    'ALLOWED_ACTOR_INTERACTION_KINDS',
    'ALLOWED_ACTOR_RELATIONSHIP_KINDS',
    'ALLOWED_ACTOR_RELATIONSHIP_EFFECTS',
    '_is_non_empty_string',
    '_require_non_empty_string',
    '_require_non_empty_list',
    '_validate_iso_timestamp',
    '_clamp',
    'LineageRecord',
    'Assumption',
]
