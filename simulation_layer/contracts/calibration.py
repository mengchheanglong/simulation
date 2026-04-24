"""Calibration and observed-outcome contracts."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from typing import Any, Mapping

from .common import *  # noqa: F401,F403
from .packets import *  # noqa: F401,F403
from .results import *  # noqa: F401,F403

@dataclass(slots=True)
class CalibrationRecord:
    schema_version: str
    simulation_id: str
    scenario_id: str
    observed_at: str | None
    outcome_status: str
    recorded_assumptions: list[Assumption]
    predicted_outcome_summary: dict[str, Any]
    actual_outcome_summary: dict[str, Any]
    delta_notes: list[str]
    confidence_adjustment_note: str
    source_result_lineage_id: str | None = None
    lineage: LineageRecord | None = None

    def validate(self) -> None:
        _require_non_empty_string("schema_version", self.schema_version)
        _require_non_empty_string("simulation_id", self.simulation_id)
        _require_non_empty_string("scenario_id", self.scenario_id)
        _validate_iso_timestamp("observed_at", self.observed_at, allow_null=True)
        if self.outcome_status not in ALLOWED_CALIBRATION_STATUSES:
            raise ValueError(
                f"outcome_status must be one of {sorted(ALLOWED_CALIBRATION_STATUSES)}"
            )
        for assumption in self.recorded_assumptions:
            assumption.validate()
        if not isinstance(self.predicted_outcome_summary, Mapping):
            raise ValueError("predicted_outcome_summary must be a mapping")
        if not isinstance(self.actual_outcome_summary, Mapping):
            raise ValueError("actual_outcome_summary must be a mapping")
        if not isinstance(self.delta_notes, list):
            raise ValueError("delta_notes must be a list")
        _require_non_empty_string("confidence_adjustment_note", self.confidence_adjustment_note)
        if self.source_result_lineage_id is not None:
            _require_non_empty_string("source_result_lineage_id", self.source_result_lineage_id)
        if self.lineage is not None:
            self.lineage.validate()
            if self.source_result_lineage_id is not None and self.lineage.parent_lineage_id not in {
                None,
                self.source_result_lineage_id,
            }:
                raise ValueError("calibration lineage parent must be empty or match source_result_lineage_id")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

@dataclass(slots=True)
class ObservedActorResponseSignal:
    actor_id: str
    observed_response_kind: str
    observed_timing: str
    observed_intensity: float
    notes: list[str] = field(default_factory=list)

    def validate(self) -> None:
        _require_non_empty_string("actor_id", self.actor_id)
        if self.observed_response_kind not in ALLOWED_ACTOR_RESPONSE_KINDS:
            raise ValueError(
                f"observed_response_kind must be one of {sorted(ALLOWED_ACTOR_RESPONSE_KINDS)}"
            )
        if self.observed_timing not in ALLOWED_ACTOR_RESPONSE_TIMINGS:
            raise ValueError(
                f"observed_timing must be one of {sorted(ALLOWED_ACTOR_RESPONSE_TIMINGS)}"
            )
        if not 0.0 <= self.observed_intensity <= 10.0:
            raise ValueError("observed_intensity must be between 0.0 and 10.0")
        if not isinstance(self.notes, list):
            raise ValueError("notes must be a list")

@dataclass(slots=True)
class ObservedOutcome:
    schema_version: str
    simulation_id: str
    scenario_id: str
    observed_at: str
    outcome_status: str
    actual_outcome_summary: dict[str, Any]
    actor_response_signals: list[ObservedActorResponseSignal]
    observation_notes: list[str]
    source_observation_ref: str | None = None

    def validate(self) -> None:
        _require_non_empty_string("schema_version", self.schema_version)
        _require_non_empty_string("simulation_id", self.simulation_id)
        _require_non_empty_string("scenario_id", self.scenario_id)
        _validate_iso_timestamp("observed_at", self.observed_at)
        if self.outcome_status not in ALLOWED_OBSERVED_OUTCOME_STATUSES:
            raise ValueError(
                f"outcome_status must be one of {sorted(ALLOWED_OBSERVED_OUTCOME_STATUSES)}"
            )
        if not isinstance(self.actual_outcome_summary, Mapping):
            raise ValueError("actual_outcome_summary must be a mapping")
        realized_score = self.actual_outcome_summary.get("realized_score")
        evidence_strength = self.actual_outcome_summary.get("evidence_strength")
        if not isinstance(realized_score, (int, float)) or not 0.0 <= float(realized_score) <= 10.0:
            raise ValueError("actual_outcome_summary.realized_score must be between 0.0 and 10.0")
        if not isinstance(evidence_strength, (int, float)) or not 0.0 <= float(evidence_strength) <= 1.0:
            raise ValueError("actual_outcome_summary.evidence_strength must be between 0.0 and 1.0")
        for list_key in ("observed_upside", "observed_downside"):
            value = self.actual_outcome_summary.get(list_key)
            if not isinstance(value, list):
                raise ValueError(f"actual_outcome_summary.{list_key} must be a list")
        if not isinstance(self.actor_response_signals, list):
            raise ValueError("actor_response_signals must be a list")
        seen_actor_ids: set[str] = set()
        for signal in self.actor_response_signals:
            signal.validate()
            if signal.actor_id in seen_actor_ids:
                raise ValueError("actor_response_signals actor_id values must be unique")
            seen_actor_ids.add(signal.actor_id)
        if not isinstance(self.observation_notes, list):
            raise ValueError("observation_notes must be a list")
        if self.source_observation_ref is not None:
            _require_non_empty_string("source_observation_ref", self.source_observation_ref)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

