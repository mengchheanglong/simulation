"""CLI for execution handoff proposal artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from simulation_layer.contracts import ObservedActorResponseSignal
from simulation_layer.outputs.mission_control import load_mission_control_bundle
from simulation_layer.io.serde import write_json

from .builder import build_execution_outcome_artifacts, build_execution_proposal, build_execution_run_state
from .fixtures import build_example_execution_proposal
from .json_schema import write_schema_artifacts


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Execution Integration Layer CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    propose = subparsers.add_parser("propose-execution", help="Build an execution proposal from a Mission Control bundle")
    propose.add_argument("--bundle", required=True, help="Path to mission_control_bundle.json")
    propose.add_argument("--output", required=True, help="Path to write execution_proposal.json")
    propose.add_argument("--approved-by", required=True, help="Approver identity")
    propose.add_argument("--approval-reason", required=True, help="Why the handoff is approved")
    propose.add_argument("--destination-system", required=True, help="Destination system for the handoff")
    propose.add_argument("--decision-review", help="Optional decision_change_review.json path")
    propose.add_argument("--requested-by", help="Optional requester label")
    propose.add_argument(
        "--execution-mode",
        default="manual_handoff",
        choices=["manual_handoff", "queued_request"],
        help="Initial handoff mode",
    )

    record = subparsers.add_parser(
        "record-outcome",
        help="Record a reviewed execution outcome and write calibration-ready handoff artifacts",
    )
    record.add_argument("--proposal", required=True, help="Path to execution_proposal.json")
    record.add_argument("--output-dir", required=True, help="Directory to write outcome artifacts")
    record.add_argument("--realized-score", required=True, type=float, help="Observed realized score, 0-10")
    record.add_argument(
        "--evidence-strength",
        required=True,
        type=float,
        help="Observed evidence strength, 0-1",
    )
    record.add_argument(
        "--outcome-status",
        default="observed",
        choices=["observed", "partial", "invalidated"],
        help="Observed outcome status",
    )
    record.add_argument(
        "--execution-completion-status",
        choices=["completed", "partial", "cancelled"],
        help="Optional execution-side completion status override",
    )
    record.add_argument(
        "--observed-upside",
        action="append",
        default=[],
        help="Observed upside note, repeat for multiple values",
    )
    record.add_argument(
        "--observed-downside",
        action="append",
        default=[],
        help="Observed downside note, repeat for multiple values",
    )
    record.add_argument(
        "--observation-note",
        action="append",
        default=[],
        help="Observation note, repeat for multiple values",
    )
    record.add_argument(
        "--actor-signal-json",
        action="append",
        default=[],
        help="Optional JSON object matching ObservedActorResponseSignal fields",
    )
    record.add_argument("--source-observation-ref", help="Optional source reference for the observed outcome")

    example = subparsers.add_parser("write-example", help="Write an example execution proposal JSON")
    example_output = example.add_mutually_exclusive_group(required=True)
    example_output.add_argument("--output", help="Path to write the example proposal JSON")
    example_output.add_argument("--output-dir", help="Directory to write execution_proposal.json")

    schemas = subparsers.add_parser("write-schemas", help="Write execution integration schema artifacts")
    schemas.add_argument("--output-dir", required=True, help="Directory to write schema artifacts")

    return parser


def cmd_propose_execution(
    bundle_path: str,
    output_path: str,
    approved_by: str,
    approval_reason: str,
    destination_system: str,
    decision_review_path: str | None,
    requested_by: str | None,
    execution_mode: str,
) -> int:
    bundle = load_mission_control_bundle(bundle_path)
    decision_review = None
    if decision_review_path:
        decision_review = json.loads(Path(decision_review_path).read_text(encoding="utf-8"))
        if not isinstance(decision_review, dict):
            raise ValueError("Decision review JSON document must be an object")

    proposal = build_execution_proposal(
        bundle,
        approved_by=approved_by,
        approval_reason=approval_reason,
        destination_system=destination_system,
        requested_by=requested_by,
        execution_mode=execution_mode,
        source_bundle_ref=str(Path(bundle_path).resolve()),
        decision_review=decision_review,
        source_review_ref=str(Path(decision_review_path).resolve()) if decision_review_path else None,
    )
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, proposal.to_dict())
    write_json(
        output.with_name("execution_run_state.json"),
        build_execution_run_state(
            proposal=proposal.to_dict(),
            proposal_ref=str(output.resolve()),
        ),
    )
    return 0


def cmd_write_example(output_path: str | None, output_dir: str | None) -> int:
    if output_dir is not None:
        output = Path(output_dir) / "execution_proposal.json"
    elif output_path is not None:
        output = Path(output_path)
    else:
        raise ValueError("output_path or output_dir is required")
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, build_example_execution_proposal().to_dict())
    return 0


def cmd_record_outcome(
    proposal_path: str,
    output_dir: str,
    realized_score: float,
    evidence_strength: float,
    outcome_status: str,
    execution_completion_status: str | None,
    observed_upside: list[str],
    observed_downside: list[str],
    observation_notes: list[str],
    actor_signal_json: list[str],
    source_observation_ref: str | None,
) -> int:
    proposal = json.loads(Path(proposal_path).read_text(encoding="utf-8"))
    if not isinstance(proposal, dict):
        raise ValueError("Execution proposal JSON document must be an object")

    actor_response_signals = [_signal_from_json(item) for item in actor_signal_json]
    artifacts = build_execution_outcome_artifacts(
        proposal,
        realized_score=realized_score,
        evidence_strength=evidence_strength,
        observed_upside=observed_upside,
        observed_downside=observed_downside,
        observation_notes=observation_notes or ["Reviewed execution outcome recorded explicitly."],
        outcome_status=outcome_status,
        actor_response_signals=actor_response_signals,
        source_observation_ref=source_observation_ref,
        source_proposal_ref=str(Path(proposal_path).resolve()),
        execution_completion_status=execution_completion_status,
    )

    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    for name, payload in artifacts.items():
        write_json(root / name, payload)
    write_json(
        root / "execution_run_state.json",
        build_execution_run_state(
            proposal=proposal,
            handoff=artifacts["execution_outcome_handoff.json"],
            proposal_ref=str(Path(proposal_path).resolve()),
            outcome_ref=str((root / "execution_outcome_handoff.json").resolve()),
        ),
    )
    return 0


def cmd_write_schemas(output_dir: str) -> int:
    write_schema_artifacts(output_dir)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "propose-execution":
        return cmd_propose_execution(
            args.bundle,
            args.output,
            args.approved_by,
            args.approval_reason,
            args.destination_system,
            args.decision_review,
            args.requested_by,
            args.execution_mode,
        )
    if args.command == "record-outcome":
        return cmd_record_outcome(
            args.proposal,
            args.output_dir,
            args.realized_score,
            args.evidence_strength,
            args.outcome_status,
            args.execution_completion_status,
            args.observed_upside,
            args.observed_downside,
            args.observation_note,
            args.actor_signal_json,
            args.source_observation_ref,
        )
    if args.command == "write-example":
        return cmd_write_example(args.output, args.output_dir)
    if args.command == "write-schemas":
        return cmd_write_schemas(args.output_dir)
    parser.error(f"Unknown command: {args.command}")
    return 2


def _signal_from_json(raw_value: str) -> ObservedActorResponseSignal:
    payload = json.loads(raw_value)
    if not isinstance(payload, dict):
        raise ValueError("actor signal JSON must decode to an object")
    signal = ObservedActorResponseSignal(
        actor_id=str(payload["actor_id"]),
        observed_response_kind=str(payload["observed_response_kind"]),
        observed_timing=str(payload["observed_timing"]),
        observed_intensity=float(payload["observed_intensity"]),
        notes=list(payload.get("notes", [])),
    )
    signal.validate()
    return signal
