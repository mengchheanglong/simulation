"""CLI for reviewable learning proposal artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from simulation_layer.io.serde import write_json

from .builder import build_learning_update_artifacts
from .fixtures import build_example_learning_update_artifacts
from .json_schema import write_schema_artifacts


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Learning Pipeline CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    propose = subparsers.add_parser(
        "propose-learning-update",
        help="Build a reviewable learning update proposal from calibration history and config artifacts",
    )
    propose.add_argument("--calibration-history", required=True, help="Path to calibration_history_view.json")
    propose.add_argument("--scoring-config", required=True, help="Path to branch scoring config JSON")
    propose.add_argument("--decision-review-policy", required=True, help="Path to decision review policy JSON")
    propose.add_argument("--counterfactual-replay", help="Optional path to counterfactual_replay_corpus.json")
    propose.add_argument("--output-dir", required=True, help="Directory for proposal artifacts")

    example = subparsers.add_parser("write-example", help="Write example learning proposal artifacts")
    example.add_argument("--output-dir", required=True, help="Directory for example learning artifacts")

    schemas = subparsers.add_parser("write-schemas", help="Write learning pipeline schema artifacts")
    schemas.add_argument("--output-dir", required=True, help="Directory for schema artifacts")

    return parser


def _load_object(path: str) -> dict[str, object]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a top-level JSON object")
    return data


def cmd_propose_learning_update(
    calibration_history_path: str,
    scoring_config_path: str,
    decision_review_policy_path: str,
    counterfactual_replay_path: str | None,
    output_dir: str,
) -> int:
    artifacts = build_learning_update_artifacts(
        _load_object(calibration_history_path),
        _load_object(scoring_config_path),
        _load_object(decision_review_policy_path),
        counterfactual_replay_corpus=(
            _load_object(counterfactual_replay_path) if counterfactual_replay_path else None
        ),
        calibration_history_ref=str(Path(calibration_history_path).resolve()),
        scoring_config_ref=str(Path(scoring_config_path).resolve()),
        decision_review_policy_ref=str(Path(decision_review_policy_path).resolve()),
        counterfactual_replay_ref=(
            str(Path(counterfactual_replay_path).resolve()) if counterfactual_replay_path else None
        ),
        proposal_ref=str((Path(output_dir) / "learning_update_proposal.json").resolve()),
    )
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    for filename, payload in artifacts.items():
        write_json(root / filename, payload)
    return 0


def cmd_write_example(output_dir: str) -> int:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    for filename, payload in build_example_learning_update_artifacts().items():
        write_json(root / filename, payload)
    return 0


def cmd_write_schemas(output_dir: str) -> int:
    write_schema_artifacts(output_dir)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "propose-learning-update":
        return cmd_propose_learning_update(
            args.calibration_history,
            args.scoring_config,
            args.decision_review_policy,
            args.counterfactual_replay,
            args.output_dir,
        )
    if args.command == "write-example":
        return cmd_write_example(args.output_dir)
    if args.command == "write-schemas":
        return cmd_write_schemas(args.output_dir)
    parser.error(f"Unknown command: {args.command}")
    return 2
