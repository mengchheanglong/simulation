"""Five-question packet builder surface.

This module exposes the ``simulate_decision`` entry point, the ``FiveQuestionResult``
typed result object, and the ``CandidateInput`` / ``CandidateMapping`` types used by
the Phase 1 friction-reduction work.

The builder is a thin wrapper over the existing scenario assembly helper
(``build_simulation_packet_from_candidates``) and the existing branch
comparison engine. It does not reimplement engine logic, scenario assembly,
or brief construction; it only fills sensible defaults for sections the
five-question caller does not author and validates inputs in the order
required by Phase 1 acceptance criterion 1.9.
"""

from __future__ import annotations

import re
import secrets
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import (
    Any,
    Literal,
    Mapping,
    NotRequired,
    Required,
    Sequence,
    TypedDict,
    Union,
)

from ..contracts import (
    Assumption,
    GoalPacket,
    KernelSnapshotPacket,
    LineageRecord,
    RunMetadata,
    SimulationPacket,
    SimulationResultPacket,
)
from ..modeling.scenario_builder import (
    CandidatePlanInput,
    build_simulation_packet_from_candidates,
)
from ..outputs.reports import build_operator_brief
from ..scoring.engine import BranchComparisonEngine
from ..scoring.sensitivity import packet_with_assumption_confidence_overrides
from .frameworks import get_framework, get_framework_names

__all__ = [
    "CandidateMapping",
    "CandidateInput",
    "FiveQuestionResult",
    "simulate_decision",
    "_normalize_candidate",
]


# ---------------------------------------------------------------------------
# Candidate input types
# ---------------------------------------------------------------------------


class CandidateMapping(TypedDict, total=False):
    """Mapping shape accepted by ``simulate_decision`` for each candidate path."""

    name: Required[str]
    core_assumption: Required[str]
    hypothesis: NotRequired[str]
    confidence: NotRequired[float]
    sensitivity: NotRequired[Literal["high", "medium", "low"]]
    plan_outline: NotRequired[Sequence[str]]


CandidateInput = Union[CandidateMapping, tuple[str, str], str]


# ---------------------------------------------------------------------------
# Five-question result object
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class FiveQuestionResult:
    """Typed result returned by ``simulate_decision``.

    ``packet`` is the produced :class:`SimulationPacket`, ``result`` is the
    :class:`SimulationResultPacket` from the engine, ``brief`` is the
    operator brief mapping, and ``recommended_next_step`` is extracted from
    the brief for one-line agent access.
    """

    packet: SimulationPacket
    result: SimulationResultPacket
    brief: dict[str, Any]
    recommended_next_step: dict[str, Any]
    enable_external_actors: bool = False

    def to_run_dir(self, path: str | Path) -> Path:
        """Write the same packet and artifact files that ``cmd_run --with-calibration`` writes.

        The path is resolved, its parent directory is ensured to exist, and
        the writer is delegated to the shared ``_write_run_artifacts`` helper
        in ``simulation_layer.cli`` so the builder and the CLI share one
        writer path.
        """

        # Local import to avoid a circular dependency between
        # ``simulation_layer.examples.builders`` and ``simulation_layer.cli``
        # (``cli`` imports the example fixture builders at module load).
        from ..cli import _write_run_artifacts

        target = Path(path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        _write_run_artifacts(self.packet, self.result, target, with_calibration=True)
        return target

    def with_overrides(self, overrides: Mapping[str, float]) -> "FiveQuestionResult":
        """Re-evaluate the same copied packet with assumption-confidence overrides."""

        shifted_packet = packet_with_assumption_confidence_overrides(self.packet, overrides)
        shifted_result = BranchComparisonEngine(
            enable_external_actor_preview=self.enable_external_actors,
        ).evaluate(shifted_packet)
        shifted_brief = build_operator_brief(shifted_packet, shifted_result)
        return FiveQuestionResult(
            packet=shifted_packet,
            result=shifted_result,
            brief=shifted_brief,
            recommended_next_step=dict(shifted_brief["brief"]["recommended_validation_step"]),
            enable_external_actors=self.enable_external_actors,
        )


# ---------------------------------------------------------------------------
# Candidate normalization
# ---------------------------------------------------------------------------


_DEFAULT_CONFIDENCE: float = 0.5
_DEFAULT_SENSITIVITY: Literal["high", "medium", "low"] = "medium"
_DEFAULT_ASSUMPTION_TYPE: str = "operational"


def _slugify(value: str) -> str:
    """Lowercase, alphanumeric-only slug used to build deterministic ids."""

    slug = re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")
    return slug or "candidate"


def _normalize_candidate(item: CandidateInput, position: int) -> CandidatePlanInput:
    """Normalize a five-question candidate input to a :class:`CandidatePlanInput`.

    Accepted shapes:

    - ``"Name:assumption"`` string. Split on the first ``:``; both halves must be
      non-empty after stripping.
    - ``(name, assumption)`` tuple of length 2.
    - :class:`CandidateMapping` (or any ``Mapping``) with required ``name`` and
      ``core_assumption`` keys plus optional ``hypothesis``, ``confidence``,
      ``sensitivity``, and ``plan_outline``.

    ``position`` is the candidate's index in the caller-supplied sequence and is
    surfaced in error messages so callers can locate the offending entry.
    """

    name: str
    core_assumption: str
    hypothesis: str | None = None
    confidence: float = _DEFAULT_CONFIDENCE
    sensitivity: Literal["high", "medium", "low"] = _DEFAULT_SENSITIVITY
    plan_outline_override: Sequence[str] | None = None

    if isinstance(item, str):
        if ":" not in item:
            raise ValueError(
                f"candidate at position {position} must be 'Name:assumption' "
                f"(got: {item!r})"
            )
        raw_name, raw_assumption = item.split(":", 1)
        name = raw_name.strip()
        core_assumption = raw_assumption.strip()
        if not name or not core_assumption:
            raise ValueError(
                f"candidate at position {position} must have non-empty name and "
                f"assumption (got: {item!r})"
            )
    elif isinstance(item, tuple):
        if len(item) != 2:
            raise ValueError(
                f"candidate at position {position} tuple must have length 2 "
                f"(got length {len(item)})"
            )
        raw_name, raw_assumption = item
        if not isinstance(raw_name, str) or not isinstance(raw_assumption, str):
            raise ValueError(
                f"candidate at position {position} tuple must contain two strings"
            )
        name = raw_name.strip()
        core_assumption = raw_assumption.strip()
        if not name or not core_assumption:
            raise ValueError(
                f"candidate at position {position} tuple must have non-empty "
                f"name and assumption"
            )
    elif isinstance(item, Mapping):
        raw_name = item.get("name")
        if not isinstance(raw_name, str) or not raw_name.strip():
            raise ValueError(
                f"candidate at position {position} is missing required "
                f"non-empty 'name'"
            )
        raw_assumption = item.get("core_assumption")
        if not isinstance(raw_assumption, str) or not raw_assumption.strip():
            raise ValueError(
                f"candidate at position {position} is missing required "
                f"non-empty 'core_assumption'"
            )
        name = raw_name.strip()
        core_assumption = raw_assumption.strip()

        raw_hypothesis = item.get("hypothesis")
        if raw_hypothesis is not None:
            if not isinstance(raw_hypothesis, str) or not raw_hypothesis.strip():
                raise ValueError(
                    f"candidate at position {position} has empty 'hypothesis'"
                )
            hypothesis = raw_hypothesis.strip()

        raw_confidence = item.get("confidence")
        if raw_confidence is not None:
            try:
                confidence = float(raw_confidence)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"candidate at position {position} has non-numeric 'confidence'"
                ) from exc
            if not 0.0 <= confidence <= 1.0:
                raise ValueError(
                    f"candidate at position {position} 'confidence' must be in "
                    f"[0.0, 1.0] (got: {confidence})"
                )

        raw_sensitivity = item.get("sensitivity")
        if raw_sensitivity is not None:
            if raw_sensitivity not in ("high", "medium", "low"):
                raise ValueError(
                    f"candidate at position {position} 'sensitivity' must be one "
                    f"of 'high', 'medium', 'low' (got: {raw_sensitivity!r})"
                )
            sensitivity = raw_sensitivity  # type: ignore[assignment]

        raw_plan_outline = item.get("plan_outline")
        if raw_plan_outline is not None:
            if isinstance(raw_plan_outline, str) or not isinstance(
                raw_plan_outline, Sequence
            ):
                raise ValueError(
                    f"candidate at position {position} 'plan_outline' must be a "
                    f"sequence of strings"
                )
            plan_outline_override = [str(step) for step in raw_plan_outline]
    else:
        raise ValueError(
            f"candidate at position {position} must be a string, 2-tuple, or "
            f"mapping (got: {type(item).__name__})"
        )

    if hypothesis is None:
        hypothesis = core_assumption

    plan_outline: Sequence[str]
    if plan_outline_override is not None and len(plan_outline_override) > 0:
        plan_outline = plan_outline_override
    else:
        plan_outline = [f"Test: {name}"]

    slug = _slugify(name)
    assumption = Assumption(
        assumption_id=f"a_{position + 1}_{slug}",
        statement=core_assumption,
        type=_DEFAULT_ASSUMPTION_TYPE,
        confidence=confidence,
        sensitivity=sensitivity,
    )

    return CandidatePlanInput(
        name=name,
        hypothesis=hypothesis,
        plan_outline=plan_outline,
        assumptions=[assumption],
    )


# ---------------------------------------------------------------------------
# Default packet section builders
# ---------------------------------------------------------------------------


_DEFAULT_DECISION_QUESTION_FALLBACK = "Operator-authored bounded decision packet."


def _generate_simulation_id() -> str:
    """Build a fresh ``sim_ask_<ms>_<6hex>`` identifier."""

    return f"sim_ask_{int(time.time() * 1000)}_{secrets.token_hex(3)}"


def _build_default_goal(
    *,
    simulation_id: str,
    decision_question: str,
    time_horizon: str,
    success_criteria: Sequence[str] | str | None,
    constraints: Sequence[str] | None,
) -> GoalPacket:
    if isinstance(success_criteria, str):
        criteria_list = [success_criteria.strip()] if success_criteria.strip() else []
    elif success_criteria is None:
        criteria_list = []
    else:
        criteria_list = [str(item).strip() for item in success_criteria if str(item).strip()]
    if not criteria_list:
        criteria_list = ["Get a credible signal that informs the next decision."]

    if constraints is None:
        constraint_list: list[str] = []
    else:
        constraint_list = [str(item).strip() for item in constraints if str(item).strip()]
    if not constraint_list:
        constraint_list = ["Keep the next step reversible."]

    return GoalPacket(
        goal_id=f"goal_{simulation_id}",
        goal_statement=decision_question.strip(),
        why_now="Operator authored a bounded five-question decision packet.",
        constraints=constraint_list,
        success_criteria=criteria_list,
        time_horizon=time_horizon,
    )


def _build_default_kernel_snapshot(
    *,
    simulation_id: str,
    candidates: Sequence[CandidatePlanInput],
) -> KernelSnapshotPacket:
    candidate_plan_refs = [
        candidate.source_candidate_ref
        or candidate.scenario_id
        or f"candidate_plan:{_slugify(candidate.name)}"
        for candidate in candidates
    ]
    return KernelSnapshotPacket(
        snapshot_id=f"ksnap_{simulation_id}",
        captured_at=datetime.now(timezone.utc).isoformat(),
        copied_state_source="five_question_builder",
        system_status_summary="Operator-authored bounded decision packet.",
        org_state={
            "roles": ["operator"],
            "coordination_notes": [
                "Operator review is the main approval bottleneck for this decision.",
            ],
        },
        active_capabilities=["operator_review"],
        current_bottlenecks=["limited operator attention"],
        review_pressure="medium",
        candidate_plan_refs=candidate_plan_refs,
    )


def _build_default_run_metadata(*, lineage_id: str) -> RunMetadata:
    return RunMetadata(
        created_at=datetime.now(timezone.utc).isoformat(),
        purpose="five_question_builder",
        notes=[],
        random_seed=None,
        lineage=LineageRecord(
            lineage_id=f"{lineage_id}.run_metadata",
            parent_lineage_id=lineage_id,
            source_kind="run_metadata",
            source_ref="builders.simulate_decision",
        ),
    )


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def simulate_decision(
    decision_question: str,
    *,
    time_horizon: str = "30d",
    candidates: Sequence[CandidateInput],
    success_criteria: Sequence[str] | str | None = None,
    constraints: Sequence[str] | None = None,
    framework: str = "lean_validation",
    enable_external_actors: bool = False,
) -> FiveQuestionResult:
    """Build a bounded five-question :class:`SimulationPacket`, evaluate it, and return the brief.

    Validation order (mirrors design AC 1.9):

    1. Reject unknown framework names with a ``ValueError`` listing the four
       valid identifiers.
    2. Reject candidate counts outside ``[2, 5]`` with a ``ValueError``
       describing the observed count.
    3. Normalize candidates via :func:`_normalize_candidate`.
    4. Build the packet via
       :func:`build_simulation_packet_from_candidates`.
    5. Evaluate via :class:`BranchComparisonEngine`.

    The engine is never invoked when validation in steps 1 or 2 fails.
    """

    if not isinstance(decision_question, str) or not decision_question.strip():
        raise ValueError("decision_question must be a non-empty string")

    valid_frameworks = get_framework_names()
    if framework not in valid_frameworks:
        raise ValueError(
            f"Unknown framework {framework!r}; expected one of "
            f"{list(valid_frameworks)}."
        )

    candidate_list = list(candidates)
    if not 2 <= len(candidate_list) <= 5:
        raise ValueError(
            f"candidates must contain between 2 and 5 entries "
            f"(got {len(candidate_list)})."
        )

    normalized_candidates = [
        _normalize_candidate(item, position)
        for position, item in enumerate(candidate_list)
    ]

    simulation_id = _generate_simulation_id()
    lineage_id = f"lineage.packet.{simulation_id}"
    goal = _build_default_goal(
        simulation_id=simulation_id,
        decision_question=decision_question,
        time_horizon=time_horizon,
        success_criteria=success_criteria,
        constraints=constraints,
    )
    kernel_snapshot = _build_default_kernel_snapshot(
        simulation_id=simulation_id,
        candidates=normalized_candidates,
    )
    scoring_framework = get_framework(framework)
    run_metadata = _build_default_run_metadata(lineage_id=lineage_id)
    lineage = LineageRecord(
        lineage_id=lineage_id,
        source_kind="simulation_packet",
        source_ref="builders.simulate_decision",
    )

    packet = build_simulation_packet_from_candidates(
        schema_version="sim.v0.packet.1",
        simulation_id=simulation_id,
        decision_question=decision_question.strip(),
        goal=goal,
        kernel_snapshot=kernel_snapshot,
        candidate_plans=normalized_candidates,
        scoring_framework=scoring_framework,
        shared_assumptions=[],
        requested_by="operator",
        run_metadata=run_metadata,
        lineage=lineage,
    )

    engine = BranchComparisonEngine(
        enable_external_actor_preview=enable_external_actors,
    )
    result = engine.evaluate(packet)
    brief = build_operator_brief(packet, result)
    recommended_next_step = dict(brief["brief"]["recommended_validation_step"])

    return FiveQuestionResult(
        packet=packet,
        result=result,
        brief=brief,
        recommended_next_step=recommended_next_step,
        enable_external_actors=enable_external_actors,
    )
