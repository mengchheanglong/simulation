"""CLI for bounded world runtime artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from simulation_layer.outputs.mission_control import load_mission_control_bundle
from simulation_layer.io.serde import write_json

from .builder import (
    build_world_runtime_preparation,
    build_world_runtime_run_state,
    build_world_runtime_seed_packet,
)
from .fixtures import build_example_world_runtime_artifacts
from .json_schema import write_schema_artifacts
from .runtime import run_world_runtime


def _positive_int(value: str) -> int:
    """argparse type that rejects zero/negative values."""

    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("cycle-limit must be >= 1")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="World Runtime CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    seed = subparsers.add_parser("build-seed", help="Build a world-runtime seed packet from a Mission Control bundle")
    seed.add_argument("--bundle", required=True, help="Path to mission_control_bundle.json")
    seed.add_argument("--output", required=True, help="Path to write world_runtime_seed_packet.json")
    seed.add_argument("--cycle-limit", type=_positive_int, default=3, help="Bounded runtime cycle limit")
    seed.add_argument("--runtime-budget", default="bounded_small", help="Runtime budget label")
    seed.add_argument("--stress-note", help="Optional operator note for what to stress in the runtime")

    prepare = subparsers.add_parser(
        "prepare-run",
        help="Build a reviewable preparation artifact and seed packet from a Mission Control bundle",
    )
    prepare.add_argument("--bundle", required=True, help="Path to mission_control_bundle.json")
    prepare.add_argument("--output-dir", required=True, help="Directory to write preparation artifacts")
    prepare.add_argument("--cycle-limit", type=_positive_int, default=3, help="Bounded runtime cycle limit")
    prepare.add_argument("--runtime-budget", default="bounded_small", help="Runtime budget label")
    prepare.add_argument("--stress-note", help="Optional operator note for what to stress in the runtime")

    run = subparsers.add_parser("run", help="Run the bounded world runtime from a seed packet")
    run.add_argument("--seed", required=True, help="Path to world_runtime_seed_packet.json")
    run.add_argument("--output-dir", required=True, help="Directory for world runtime outputs")

    example = subparsers.add_parser("write-example", help="Write example world runtime artifacts")
    example.add_argument("--output-dir", required=True, help="Directory for example artifacts")

    schemas = subparsers.add_parser("write-schemas", help="Write world runtime schema artifacts")
    schemas.add_argument("--output-dir", required=True, help="Directory for schema artifacts")

    return parser


def cmd_build_seed(
    bundle_path: str,
    output_path: str,
    cycle_limit: int,
    runtime_budget: str,
    stress_note: str | None,
) -> int:
    bundle = load_mission_control_bundle(bundle_path)
    seed = build_world_runtime_seed_packet(
        bundle,
        cycle_limit=cycle_limit,
        runtime_budget=runtime_budget,
        stress_note=stress_note,
        source_bundle_ref=str(Path(bundle_path).resolve()),
    )
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, seed)
    return 0


def cmd_prepare_run(
    bundle_path: str,
    output_dir: str,
    cycle_limit: int,
    runtime_budget: str,
    stress_note: str | None,
) -> int:
    bundle = load_mission_control_bundle(bundle_path)
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    preparation = build_world_runtime_preparation(
        bundle,
        cycle_limit=cycle_limit,
        runtime_budget=runtime_budget,
        stress_note=stress_note,
        source_bundle_ref=str(Path(bundle_path).resolve()),
    )
    seed = build_world_runtime_seed_packet(
        bundle,
        cycle_limit=cycle_limit,
        runtime_budget=runtime_budget,
        stress_note=stress_note,
        source_bundle_ref=str(Path(bundle_path).resolve()),
    )
    write_json(root / "world_runtime_preparation.json", preparation)
    write_json(root / "world_runtime_seed_packet.json", seed)
    return 0


def cmd_run(seed_path: str, output_dir: str) -> int:
    seed = json.loads(Path(seed_path).read_text(encoding="utf-8"))
    if not isinstance(seed, dict):
        raise ValueError("Seed packet JSON document must be an object")
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    outputs = run_world_runtime(seed)
    for filename, payload in outputs.items():
        write_json(root / filename, payload)
    write_json(
        root / "world_runtime_run_state.json",
        build_world_runtime_run_state(
            seed_packet=seed,
            outputs=outputs,
            preparation_ref=str((root / "world_runtime_preparation.json").resolve())
            if (root / "world_runtime_preparation.json").exists()
            else None,
            seed_ref=str(Path(seed_path).resolve()),
        ),
    )
    return 0


def cmd_write_example(output_dir: str) -> int:
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    for filename, payload in build_example_world_runtime_artifacts().items():
        write_json(root / filename, payload)
    return 0


def cmd_write_schemas(output_dir: str) -> int:
    write_schema_artifacts(output_dir)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "build-seed":
        return cmd_build_seed(
            args.bundle,
            args.output,
            args.cycle_limit,
            args.runtime_budget,
            args.stress_note,
        )
    if args.command == "prepare-run":
        return cmd_prepare_run(
            args.bundle,
            args.output_dir,
            args.cycle_limit,
            args.runtime_budget,
            args.stress_note,
        )
    if args.command == "run":
        return cmd_run(args.seed, args.output_dir)
    if args.command == "write-example":
        return cmd_write_example(args.output_dir)
    if args.command == "write-schemas":
        return cmd_write_schemas(args.output_dir)
    parser.error(f"Unknown command: {args.command}")
    return 2
