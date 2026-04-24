from pathlib import Path
import json
import shutil
import subprocess
import sys

from tests._paths import PROJECT_ROOT

from learning_pipeline.builder import build_learning_update_artifacts, build_learning_update_proposal
from learning_pipeline.fixtures import build_example_learning_update_artifacts, build_example_learning_update_proposal
from learning_pipeline.json_schema import (
    build_config_patch_proposal_schema,
    build_learning_update_proposal_schema,
    build_learning_run_state_schema,
)


def _load_example_inputs() -> tuple[dict[str, object], dict[str, object], dict[str, object], dict[str, object]]:
    root = PROJECT_ROOT
    calibration_history = json.loads(
        (root / "artifacts" / "goldens" / "example_calibration_history_view.json").read_text(encoding="utf-8")
    )
    scoring_config = json.loads(
        (root / "configs" / "default_branch_scoring_config.json").read_text(encoding="utf-8")
    )
    decision_review_policy = json.loads(
        (root / "configs" / "default_decision_review_policy.json").read_text(encoding="utf-8")
    )
    counterfactual_replay = json.loads(
        (root / "artifacts" / "goldens" / "example_counterfactual_replay_corpus.json").read_text(encoding="utf-8")
    )
    return calibration_history, scoring_config, decision_review_policy, counterfactual_replay


def test_learning_update_proposal_builds_from_history_and_configs() -> None:
    calibration_history, scoring_config, decision_review_policy, counterfactual_replay = _load_example_inputs()

    proposal = build_learning_update_proposal(
        calibration_history,
        scoring_config,
        decision_review_policy,
        counterfactual_replay_corpus=counterfactual_replay,
    )

    proposal.validate()
    assert proposal.status == "review_required"
    assert proposal.latest_readiness_status == "watch"
    assert proposal.learning_priorities
    assert proposal.counterfactual_replay_summary is not None
    assert proposal.scoring_config_patch.status == "proposed"
    assert proposal.decision_review_policy_patch.status == "proposed"


def test_learning_update_artifacts_include_patch_payloads() -> None:
    calibration_history, scoring_config, decision_review_policy, counterfactual_replay = _load_example_inputs()

    artifacts = build_learning_update_artifacts(
        calibration_history,
        scoring_config,
        decision_review_policy,
        counterfactual_replay_corpus=counterfactual_replay,
    )

    assert "learning_update_proposal.json" in artifacts
    assert "scoring_config_patch.json" in artifacts
    assert "decision_review_policy_patch.json" in artifacts
    assert "learning_run_state.json" in artifacts
    assert artifacts["scoring_config_patch.json"]["target_config"] == "branch_scoring_config"
    assert artifacts["decision_review_policy_patch.json"]["target_config"] == "decision_review_policy"


def test_learning_pipeline_schemas_cover_core_fields() -> None:
    learning_schema = build_learning_update_proposal_schema()
    patch_schema = build_config_patch_proposal_schema()
    run_state_schema = build_learning_run_state_schema()

    assert "scoring_config_patch" in learning_schema["required"]
    assert "decision_review_policy_patch" in learning_schema["required"]
    assert patch_schema["properties"]["status"]["enum"] == ["no_change", "proposed"]
    assert patch_schema["properties"]["urgency"]["enum"] == ["low", "medium", "high"]
    assert "counterfactual_replay_summary" in learning_schema["required"]
    assert "output_files" in run_state_schema["required"]


def test_example_learning_update_proposal_is_valid() -> None:
    proposal = build_example_learning_update_proposal()
    proposal.validate()
    payload = proposal.to_dict()

    assert payload["status"] == "review_required"
    assert payload["source_inputs"]["calibration_history_ref"] == "artifacts/goldens/example_calibration_history_view.json"
    assert payload["source_inputs"]["counterfactual_replay_ref"] == "artifacts/goldens/example_counterfactual_replay_corpus.json"


def test_cli_writes_learning_artifacts_and_schemas() -> None:
    root = PROJECT_ROOT / ".tmp-test-learning-pipeline"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    output_dir = root / "out"
    schema_dir = root / "schemas"
    repo_root = PROJECT_ROOT

    try:
        cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "learning_pipeline",
                "propose-learning-update",
                "--calibration-history",
                str(repo_root / "artifacts" / "goldens" / "example_calibration_history_view.json"),
                "--scoring-config",
                str(repo_root / "configs" / "default_branch_scoring_config.json"),
                "--decision-review-policy",
                str(repo_root / "configs" / "default_decision_review_policy.json"),
                "--counterfactual-replay",
                str(repo_root / "artifacts" / "goldens" / "example_counterfactual_replay_corpus.json"),
                "--output-dir",
                str(output_dir),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert cli.returncode == 0, cli.stderr
        proposal = json.loads((output_dir / "learning_update_proposal.json").read_text(encoding="utf-8"))
        assert proposal["status"] == "review_required"
        assert (output_dir / "scoring_config_patch.json").exists()
        assert (output_dir / "decision_review_policy_patch.json").exists()
        assert (output_dir / "learning_run_state.json").exists()

        schema_cli = subprocess.run(
            [
                sys.executable,
                "-m",
                "learning_pipeline",
                "write-schemas",
                "--output-dir",
                str(schema_dir),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert schema_cli.returncode == 0, schema_cli.stderr
        assert (schema_dir / "learning_update_proposal.schema.json").exists()
        assert (schema_dir / "config_patch_proposal.schema.json").exists()
        assert (schema_dir / "learning_run_state.schema.json").exists()
    finally:
        if root.exists():
            shutil.rmtree(root)
