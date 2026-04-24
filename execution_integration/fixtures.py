"""Example fixtures for execution integration."""

from __future__ import annotations

from simulation_layer.contracts import ObservedActorResponseSignal

from .builder import build_execution_outcome_handoff, build_execution_proposal, build_execution_run_state
from simulation_layer.examples.fixtures import (
    EXAMPLE_HISTORY_GENERATED_AT,
    build_example_decision_change_review,
    build_example_mission_control_bundle,
)


def build_example_execution_proposal():
    return build_execution_proposal(
        build_example_mission_control_bundle(),
        approved_by="operator",
        approval_reason="Ready to run the recommended validation step as the next explicit experiment.",
        destination_system="directive_kernel",
        approved_at=EXAMPLE_HISTORY_GENERATED_AT,
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
        requested_by="mission_control",
        source_bundle_ref="artifacts/goldens/example_mission_control_bundle.json",
        decision_review=build_example_decision_change_review(),
        source_review_ref="artifacts/goldens/example_decision_change_review.json",
    )


def build_example_execution_outcome_handoff():
    return build_execution_outcome_handoff(
        build_example_execution_proposal().to_dict(),
        realized_score=6.8,
        evidence_strength=0.71,
        observed_upside=[
            "User interviews completed and produced a strong repeated pain-signal.",
            "The recommended validation step clarified the strongest buyer objection quickly.",
        ],
        observed_downside=[
            "Execution cadence was slower than planned because operator review took longer than expected.",
        ],
        observation_notes=[
            "Execution remained within the approved validation-step scope.",
            "Outcome is suitable for feeding back into simulation calibration.",
        ],
        actor_response_signals=[
            ObservedActorResponseSignal(
                actor_id="actor_partner_channel",
                observed_response_kind="open_distribution",
                observed_timing="near_term",
                observed_intensity=5.8,
                notes=["Partner interest increased after proof of demand was shown."],
            )
        ],
        observed_at=EXAMPLE_HISTORY_GENERATED_AT,
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
        source_observation_ref="artifacts/goldens/example_execution_observation_notes.md",
        source_proposal_ref="artifacts/goldens/example_execution_proposal.json",
    )


def build_example_execution_run_state():
    proposal = build_example_execution_proposal().to_dict()
    handoff = build_example_execution_outcome_handoff().to_dict()
    return build_execution_run_state(
        proposal=proposal,
        handoff=handoff,
        proposal_ref="artifacts/goldens/example_execution_proposal.json",
        outcome_ref="artifacts/goldens/example_execution_outcome_handoff.json",
    )
