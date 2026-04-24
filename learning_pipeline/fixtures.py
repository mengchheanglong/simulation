"""Example fixtures for the learning pipeline."""

from __future__ import annotations

import json
from pathlib import Path

from .builder import build_learning_update_artifacts, build_learning_update_proposal


def build_example_learning_update_proposal():
    root = Path(__file__).resolve().parents[1]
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
    return build_learning_update_proposal(
        calibration_history,
        scoring_config,
        decision_review_policy,
        counterfactual_replay_corpus=counterfactual_replay,
        generated_at=calibration_history["generated_at"],
        calibration_history_ref="artifacts/goldens/example_calibration_history_view.json",
        scoring_config_ref="configs/default_branch_scoring_config.json",
        decision_review_policy_ref="configs/default_decision_review_policy.json",
        counterfactual_replay_ref="artifacts/goldens/example_counterfactual_replay_corpus.json",
    )


def build_example_learning_update_artifacts():
    root = Path(__file__).resolve().parents[1]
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
    return build_learning_update_artifacts(
        calibration_history,
        scoring_config,
        decision_review_policy,
        counterfactual_replay_corpus=counterfactual_replay,
        generated_at=calibration_history["generated_at"],
        calibration_history_ref="artifacts/goldens/example_calibration_history_view.json",
        scoring_config_ref="configs/default_branch_scoring_config.json",
        decision_review_policy_ref="configs/default_decision_review_policy.json",
        counterfactual_replay_ref="artifacts/goldens/example_counterfactual_replay_corpus.json",
        proposal_ref="artifacts/goldens/example_learning_update_proposal.json",
    )
