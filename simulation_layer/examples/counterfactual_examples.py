"""Counterfactual replay example builders."""

from __future__ import annotations

from .framework_examples import EXAMPLE_HISTORY_GENERATED_AT
from .mission_control_examples import (
    build_example_decision_change_review,
    build_example_mission_control_bundle,
    build_example_alternative_mission_control_bundle,
)


def build_example_counterfactual_replay_corpus() -> dict[str, object]:
    baseline = build_example_mission_control_bundle()
    latest = build_example_alternative_mission_control_bundle()
    review = build_example_decision_change_review()

    return {
        "schema_version": "sim.v0.counterfactual_replay_corpus.1",
        "generated_at": EXAMPLE_HISTORY_GENERATED_AT,
        "corpus_summary": {
            "case_count": 2,
            "favored_path_change_count": 1,
            "actor_enabled_case_count": 1,
        },
        "replay_cases": [
            {
                "case_id": "replay_favored_path_shift",
                "baseline_simulation_id": baseline["simulation_id"],
                "latest_simulation_id": latest["simulation_id"],
                "baseline_favored_scenario_id": baseline["compact_report"]["favored_scenario_id"],
                "latest_favored_scenario_id": latest["compact_report"]["favored_scenario_id"],
                "favored_path_changed": True,
                "confidence_delta": round(
                    float(latest["compact_report"]["overall_confidence"])
                    - float(baseline["compact_report"]["overall_confidence"]),
                    4,
                ),
                "changed_sections": list(review["changed_categories"]),
                "learning_priority": "Review favored-path sensitivity to market-proof assumptions.",
            },
            {
                "case_id": "replay_external_actor_surface_gain",
                "baseline_simulation_id": baseline["simulation_id"],
                "latest_simulation_id": latest["simulation_id"],
                "baseline_favored_scenario_id": baseline["compact_report"]["favored_scenario_id"],
                "latest_favored_scenario_id": latest["compact_report"]["favored_scenario_id"],
                "favored_path_changed": False,
                "confidence_delta": 0.0,
                "changed_sections": ["external_actors", "recommendation"],
                "learning_priority": "Track when copied-state actor pressure changes recommendation framing.",
            },
        ],
    }
