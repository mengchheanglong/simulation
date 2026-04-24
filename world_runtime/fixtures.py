"""Example fixtures for world runtime."""

from __future__ import annotations

from simulation_layer.examples.fixtures import EXAMPLE_HISTORY_GENERATED_AT, build_example_mission_control_bundle

from .builder import (
    build_world_runtime_preparation,
    build_world_runtime_run_state,
    build_world_runtime_seed_packet,
)
from .runtime import run_world_runtime


def build_example_world_runtime_artifacts() -> dict[str, dict[str, object]]:
    bundle = build_example_mission_control_bundle()
    preparation = build_world_runtime_preparation(
        bundle,
        cycle_limit=3,
        runtime_budget="bounded_small",
        stress_note="Explore how uncertainty and watchpoints evolve across a tiny sandbox run.",
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
        source_bundle_ref="artifacts/goldens/example_mission_control_bundle.json",
    )
    seed = build_world_runtime_seed_packet(
        bundle,
        cycle_limit=3,
        runtime_budget="bounded_small",
        stress_note="Explore how uncertainty and watchpoints evolve across a tiny sandbox run.",
        generated_at=EXAMPLE_HISTORY_GENERATED_AT,
        source_bundle_ref="artifacts/goldens/example_mission_control_bundle.json",
    )
    runtime_outputs = run_world_runtime(seed, generated_at=EXAMPLE_HISTORY_GENERATED_AT)
    run_state = build_world_runtime_run_state(
        seed_packet=seed,
        outputs=runtime_outputs,
        preparation_ref="artifacts/goldens/example_world_runtime_preparation.json",
        seed_ref="artifacts/goldens/example_world_runtime_seed_packet.json",
    )
    return {
        "world_runtime_preparation.json": preparation,
        "world_runtime_seed_packet.json": seed,
        **runtime_outputs,
        "world_runtime_run_state.json": run_state,
    }
