from pathlib import Path
import shutil
import subprocess
import sys
from dataclasses import replace

from tests._paths import PROJECT_ROOT

from simulation_layer.scoring.engine import BranchComparisonEngine
from simulation_layer.examples.fixtures import build_example_simulation_packet
from simulation_layer.scoring.config import (
    build_default_branch_scoring_config,
    load_scoring_config,
    scoring_config_from_dict,
    scoring_config_to_dict,
)
from simulation_layer.io.serde import load_simulation_result


def test_default_scoring_config_preserves_example_ranking_and_scores() -> None:
    packet = build_example_simulation_packet()
    result = BranchComparisonEngine().evaluate(packet)
    by_id = {scenario.scenario_id: scenario for scenario in result.scenario_results}

    assert result.comparison.ranking == [
        "scenario_mixed_mode",
        "scenario_service_first",
        "scenario_tool_first",
    ]
    assert by_id["scenario_mixed_mode"].weighted_score == 5.6777
    assert by_id["scenario_service_first"].weighted_score == 4.4091
    assert by_id["scenario_tool_first"].weighted_score == 3.9984
    assert by_id["scenario_mixed_mode"].role_interaction.constrained_roles == ["builder", "operator"]


def test_engine_accepts_explicit_default_scoring_config() -> None:
    packet = build_example_simulation_packet()
    config = build_default_branch_scoring_config()

    result = BranchComparisonEngine(config=config).evaluate(packet)

    assert result.comparison.favored_scenario_id == "scenario_mixed_mode"


def test_scoring_config_round_trips_through_dict_loader() -> None:
    config = build_default_branch_scoring_config()
    reloaded = scoring_config_from_dict(scoring_config_to_dict(config))

    assert scoring_config_to_dict(reloaded) == scoring_config_to_dict(config)


def test_external_actor_model_config_override_changes_assessment_deterministically() -> None:
    packet = build_example_simulation_packet(include_external_actors=True)
    base_config = build_default_branch_scoring_config()
    stronger_actor_config = replace(
        base_config,
        external_actor_model=replace(
            base_config.external_actor_model,
            scenario_text_pressure_bonus={
                **base_config.external_actor_model.scenario_text_pressure_bonus,
                "tool_like_competition_pressure": 1.8,
            },
        ),
    )

    base_result = BranchComparisonEngine(
        config=base_config,
        enable_external_actor_preview=True,
    ).evaluate(packet)
    stronger_result = BranchComparisonEngine(
        config=stronger_actor_config,
        enable_external_actor_preview=True,
    ).evaluate(packet)

    base_tool_first = next(
        item for item in base_result.scenario_results if item.scenario_id == "scenario_tool_first"
    )
    stronger_tool_first = next(
        item for item in stronger_result.scenario_results if item.scenario_id == "scenario_tool_first"
    )

    assert stronger_tool_first.external_actor_assessment is not None
    assert base_tool_first.external_actor_assessment is not None
    assert (
        stronger_tool_first.external_actor_assessment.competition_pressure
        > base_tool_first.external_actor_assessment.competition_pressure
    )


def test_cli_writes_default_scoring_config_and_run_can_consume_it() -> None:
    root = PROJECT_ROOT / ".tmp-test-scoring-config-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    config_path = root / "default_branch_scoring_config.json"
    packet_path = root / "packet.json"
    output_dir = root / "out"

    try:
        write_config = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-scoring-config", "--output", str(config_path)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_config.returncode == 0, write_config.stderr

        config = load_scoring_config(config_path)
        assert scoring_config_to_dict(config) == scoring_config_to_dict(build_default_branch_scoring_config())

        write_example = subprocess.run(
            [sys.executable, "-m", "simulation_layer", "write-example", "--output", str(packet_path)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_example.returncode == 0, write_example.stderr

        run_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "run",
                "--input",
                str(packet_path),
                "--output-dir",
                str(output_dir),
                "--scoring-config",
                str(config_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert run_cli.returncode == 0, run_cli.stderr

        result = load_simulation_result(output_dir / "simulation_result.json")
        assert result.comparison.ranking == [
            "scenario_mixed_mode",
            "scenario_service_first",
            "scenario_tool_first",
        ]
        assert [scenario.weighted_score for scenario in result.scenario_results] == [5.6777, 4.4091, 3.9984]
    finally:
        if root.exists():
            shutil.rmtree(root)
