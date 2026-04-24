from pathlib import Path
import shutil
import subprocess
import sys

from tests._paths import PROJECT_ROOT

from simulation_layer.outputs.decision_review_config import (
    build_default_decision_review_policy_config,
    decision_review_policy_from_dict,
    decision_review_policy_to_dict,
    load_decision_review_policy,
)


def test_decision_review_policy_round_trips_through_dict_loader() -> None:
    config = build_default_decision_review_policy_config()
    reloaded = decision_review_policy_from_dict(decision_review_policy_to_dict(config))

    assert decision_review_policy_to_dict(reloaded) == decision_review_policy_to_dict(config)


def test_cli_writes_default_decision_review_policy() -> None:
    root = PROJECT_ROOT / ".tmp-test-decision-review-policy-cli"
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    config_path = root / "default_decision_review_policy.json"

    try:
        write_config = subprocess.run(
            [
                sys.executable,
                "-m",
                "simulation_layer",
                "write-decision-review-policy",
                "--output",
                str(config_path),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        assert write_config.returncode == 0, write_config.stderr

        config = load_decision_review_policy(config_path)
        assert decision_review_policy_to_dict(config) == decision_review_policy_to_dict(
            build_default_decision_review_policy_config()
        )
    finally:
        if root.exists():
            shutil.rmtree(root)
