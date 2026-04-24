from pathlib import Path
import json
import shutil
import subprocess
import sys

from tests._paths import PROJECT_ROOT

from world_runtime.builder import (
    build_world_runtime_preparation,
    build_world_runtime_run_state,
    build_world_runtime_seed_packet,
)
from world_runtime.fixtures import build_example_world_runtime_artifacts
from world_runtime.json_schema import (
    build_world_runtime_preparation_schema,
    build_world_runtime_report_schema,
    build_world_runtime_run_state_schema,
    build_world_runtime_seed_packet_schema,
    build_world_runtime_summary_schema,
)
from world_runtime.runtime import run_world_runtime

from simulation_layer.examples.fixtures import build_example_mission_control_bundle


def test_world_runtime_seed_builds_from_bundle() -> None:
    seed = build_world_runtime_seed_packet(
        build_example_mission_control_bundle(),
        cycle_limit=3,
        runtime_budget="bounded_small",
    )

    assert seed["simulation_id"] == "sim_branch_compare_001"
    assert seed["favored_scenario_id"] == "scenario_mixed_mode"
    assert seed["cycle_limit"] == 3
    assert seed["seed_state"]["recommended_validation_step"]["name"]
    assert seed["interventions"]
    assert seed["activation_sets"]


def test_world_runtime_preparation_builds_reviewable_controls() -> None:
    preparation = build_world_runtime_preparation(
        build_example_mission_control_bundle(),
        cycle_limit=3,
        runtime_budget="bounded_small",
    )

    assert preparation["preparation_summary"]["intervention_count"] >= 1
    assert len(preparation["activation_sets"]) == 3


def test_world_runtime_run_emits_summary_and_report() -> None:
    seed = build_world_runtime_seed_packet(
        build_example_mission_control_bundle(),
        cycle_limit=3,
        runtime_budget="bounded_small",
    )
    outputs = run_world_runtime(seed)

    assert "world_runtime_summary.json" in outputs
    assert "world_runtime_report.json" in outputs
    assert outputs["world_runtime_summary.json"]["cycle_count"] == 3
    assert outputs["world_runtime_summary.json"]["intervention_count"] >= 1
    assert outputs["world_runtime_summary.json"]["cycle_summaries"][0]["event_summaries"]
    assert outputs["world_runtime_report.json"]["key_runtime_observations"]


def test_world_runtime_run_state_tracks_outputs() -> None:
    seed = build_world_runtime_seed_packet(
        build_example_mission_control_bundle(),
        cycle_limit=3,
        runtime_budget="bounded_small",
    )
    outputs = run_world_runtime(seed)
    run_state = build_world_runtime_run_state(seed_packet=seed, outputs=outputs)

    assert run_state["status"] == "completed"
    assert "world_runtime_summary.json" in run_state["output_files"]


def test_world_runtime_rejects_invalid_cycle_limit() -> None:
    bundle = build_example_mission_control_bundle()

    try:
        build_world_runtime_seed_packet(bundle, cycle_limit=0)
    except ValueError as exc:
        assert "cycle_limit must be >= 1" in str(exc)
    else:
        raise AssertionError("Expected invalid cycle limit to raise ValueError")


def test_world_runtime_schemas_cover_core_fields() -> None:
    seed_schema = build_world_runtime_seed_packet_schema()
    preparation_schema = build_world_runtime_preparation_schema()
    summary_schema = build_world_runtime_summary_schema()
    report_schema = build_world_runtime_report_schema()
    run_state_schema = build_world_runtime_run_state_schema()

    assert "preparation_summary" in preparation_schema["required"]
    assert "seed_state" in seed_schema["required"]
    assert "cycle_summaries" in summary_schema["required"]
    assert "key_runtime_observations" in report_schema["required"]
    assert "output_files" in run_state_schema["required"]


def test_example_world_runtime_artifacts_are_present() -> None:
    artifacts = build_example_world_runtime_artifacts()

    assert "world_runtime_seed_packet.json" in artifacts
    assert "world_runtime_preparation.json" in artifacts
    assert "world_runtime_summary.json" in artifacts
    assert "world_runtime_report.json" in artifacts
    assert "world_runtime_run_state.json" in artifacts
    assert artifacts["world_runtime_summary.json"]["dominant_runtime_signal"]


def test_cli_builds_and_runs_world_runtime() -> None:
    root = PROJECT_ROOT / ".tmp-test-world-runtime"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    bundle_path = root / "bundle.json"
    seed_path = root / "world_runtime_seed_packet.json"
    out_dir = root / "out"
    schema_dir = root / "schemas"

    try:
        bundle_path.write_text(
            json.dumps(build_example_mission_control_bundle(), indent=2),
            encoding="utf-8",
        )

        seed_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "world_runtime",
                "build-seed",
                "--bundle",
                str(bundle_path),
                "--output",
                str(seed_path),
                "--cycle-limit",
                "3",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert seed_cli.returncode == 0, seed_cli.stderr
        seed = json.loads(seed_path.read_text(encoding="utf-8"))
        assert seed["cycle_limit"] == 3

        prepare_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "world_runtime",
                "prepare-run",
                "--bundle",
                str(bundle_path),
                "--output-dir",
                str(out_dir),
                "--cycle-limit",
                "3",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert prepare_cli.returncode == 0, prepare_cli.stderr
        assert (out_dir / "world_runtime_preparation.json").exists()

        run_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "world_runtime",
                "run",
                "--seed",
                str(seed_path),
                "--output-dir",
                str(out_dir),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert run_cli.returncode == 0, run_cli.stderr
        assert (out_dir / "world_runtime_summary.json").exists()
        assert (out_dir / "world_runtime_report.json").exists()
        assert (out_dir / "world_runtime_run_state.json").exists()

        schema_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "world_runtime",
                "write-schemas",
                "--output-dir",
                str(schema_dir),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert schema_cli.returncode == 0, schema_cli.stderr
        assert (schema_dir / "world_runtime_seed_packet.schema.json").exists()
        assert (schema_dir / "world_runtime_preparation.schema.json").exists()
        assert (schema_dir / "world_runtime_summary.schema.json").exists()
        assert (schema_dir / "world_runtime_report.schema.json").exists()
        assert (schema_dir / "world_runtime_run_state.schema.json").exists()
    finally:
        if root.exists():
            shutil.rmtree(root)


def test_cli_rejects_invalid_cycle_limit() -> None:
    root = PROJECT_ROOT / ".tmp-test-world-runtime-invalid"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    bundle_path = root / "bundle.json"
    seed_path = root / "world_runtime_seed_packet.json"

    try:
        bundle_path.write_text(
            json.dumps(build_example_mission_control_bundle(), indent=2),
            encoding="utf-8",
        )
        seed_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "world_runtime",
                "build-seed",
                "--bundle",
                str(bundle_path),
                "--output",
                str(seed_path),
                "--cycle-limit",
                "0",
            ],
            check=False,
            capture_output=True,
            text=True,
        )

        assert seed_cli.returncode != 0
        assert "cycle-limit must be >= 1" in seed_cli.stderr
        assert not seed_path.exists()
    finally:
        if root.exists():
            shutil.rmtree(root)
