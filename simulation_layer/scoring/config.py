"""Explicit scoring configuration for the Simulation Layer v0 engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class KeywordSets:
    fast_signal: frozenset[str]
    slow_signal: frozenset[str]
    leverage: frozenset[str]
    learning: frozenset[str]
    reversible: frozenset[str]
    lock_in: frozenset[str]


@dataclass(frozen=True, slots=True)
class BurdenConfig:
    resource_burden: dict[str, float]
    default_burden: float


@dataclass(frozen=True, slots=True)
class ReviewPressureConfig:
    operator_load_penalty: dict[str, float]
    scenario_confidence_penalty: dict[str, float]
    default_operator_load_penalty: float
    default_scenario_confidence_penalty: float


@dataclass(frozen=True, slots=True)
class ScoreWeightConfig:
    progress_base_confidence: float
    progress_learning: float
    progress_speed: float
    progress_leverage: float
    progress_risk_exposure: float
    base_confidence_multiplier: float
    learning_high_sensitivity_bonus: float
    leverage_cash_penalty: float
    reversibility_cash_penalty: float
    time_to_signal_coordination_penalty: float
    time_to_signal_fast_bonus: float
    time_to_signal_slow_penalty: float
    operator_coordination_multiplier: float
    risk_high_sensitivity_penalty: float
    risk_medium_sensitivity_penalty: float
    risk_low_sensitivity_penalty: float
    risk_burden_penalty: float
    progress_role_throughput_penalty: float
    time_to_signal_role_coordination_penalty: float
    operator_load_role_review_penalty: float
    risk_role_constraint_penalty: float
    scenario_confidence_role_penalty: float


@dataclass(frozen=True, slots=True)
class ThresholdConfig:
    high_burden_threshold: float
    dependency_threshold: float
    low_assumption_confidence_threshold: float
    favored_confidence_note_threshold: float
    ranking_closeness_threshold: float
    comparison_missing_info_threshold: float
    reversibility_watch_threshold: float
    scenario_confidence_floor: float
    scenario_confidence_ceiling: float


@dataclass(frozen=True, slots=True)
class ScoreBaseConfig:
    time_to_signal: float
    learning_value: float
    long_term_leverage: float
    reversibility: float


@dataclass(frozen=True, slots=True)
class RoleModelConfig:
    load_rank: dict[str, float]
    coordination_mode_penalty: dict[str, float]
    review_pressure_throughput_penalty: dict[str, float]
    default_role_confidence: float
    default_review_pressure_throughput_penalty: float


@dataclass(frozen=True, slots=True)
class EnvironmentModelConfig:
    impact_rank: dict[str, float]
    category_pressure_bias: dict[str, float]
    delay_keywords: frozenset[str]
    market_keywords: frozenset[str]
    uncertainty_keywords: frozenset[str]
    default_factor_confidence: float


@dataclass(frozen=True, slots=True)
class ExternalActorModelConfig:
    level_rank: dict[str, float]
    stance_relevance_bias: dict[str, float]
    actor_type_keywords: dict[str, tuple[str, ...]]
    actor_type_relevance_bias: dict[str, float]
    actor_selection_limit: int
    competitive_pressure_weights: dict[str, float]
    constraining_friction_weights: dict[str, float]
    supportive_ecosystem_weights: dict[str, float]
    neutral_friction_influence_multiplier: float
    actor_type_pressure_bonus: dict[str, float]
    actor_type_friction_bonus: dict[str, float]
    actor_type_support_bonus: dict[str, float]
    scenario_text_pressure_bonus: dict[str, float]
    response_intensity_influence_weight: float
    response_intensity_responsiveness_weight: float
    response_kind_intensity_offsets: dict[str, float]
    response_effect_aggregate_multiplier: float
    interaction_cycle_count: int
    interaction_kind_multipliers: dict[str, float]
    interaction_effect_multipliers: dict[str, float]
    interaction_volatility_multiplier: float
    interaction_carryover_multiplier: float
    interaction_prior_volatility_weight: float
    interaction_cycle_decay: float


@dataclass(frozen=True, slots=True)
class BranchScoringConfig:
    keywords: KeywordSets
    burdens: BurdenConfig
    review_pressure: ReviewPressureConfig
    role_model: RoleModelConfig
    environment_model: EnvironmentModelConfig
    external_actor_model: ExternalActorModelConfig
    weights: ScoreWeightConfig
    thresholds: ThresholdConfig
    bases: ScoreBaseConfig


def build_default_branch_scoring_config() -> BranchScoringConfig:
    return BranchScoringConfig(
        keywords=KeywordSets(
            fast_signal=frozenset(
                {"interview", "service", "offer", "pilot", "manual", "validate", "test", "prototype", "research"}
            ),
            slow_signal=frozenset({"tool", "product", "platform", "build", "automation", "infrastructure"}),
            leverage=frozenset({"tool", "automation", "repeatable", "scale", "system", "product", "platform"}),
            learning=frozenset({"interview", "research", "experiment", "feedback", "pilot", "validate", "test"}),
            reversible=frozenset({"narrow", "pilot", "prototype", "manual", "service", "experiment"}),
            lock_in=frozenset({"hire", "platform", "broad", "infrastructure", "automation", "product"}),
        ),
        burdens=BurdenConfig(
            resource_burden={"low": 2.0, "medium": 5.0, "high": 8.0},
            default_burden=5.0,
        ),
        review_pressure=ReviewPressureConfig(
            operator_load_penalty={"low": 0.0, "medium": 0.6, "high": 1.4},
            scenario_confidence_penalty={"low": 0.0, "medium": 0.04, "high": 0.08},
            default_operator_load_penalty=0.8,
            default_scenario_confidence_penalty=0.05,
        ),
        role_model=RoleModelConfig(
            load_rank={"low": 1.0, "medium": 2.0, "high": 3.0},
            coordination_mode_penalty={
                "independent": 0.2,
                "collaborative": 0.7,
                "review_heavy": 1.1,
            },
            review_pressure_throughput_penalty={"low": 0.0, "medium": 0.5, "high": 1.0},
            default_role_confidence=0.65,
            default_review_pressure_throughput_penalty=0.6,
        ),
        environment_model=EnvironmentModelConfig(
            impact_rank={"low": 1.0, "medium": 2.0, "high": 3.0},
            category_pressure_bias={
                "market": 1.3,
                "timing": 1.1,
                "resource": 1.0,
                "domain": 1.2,
            },
            delay_keywords=frozenset({"delay", "wait", "approval", "review", "manual", "service"}),
            market_keywords=frozenset({"buyer", "market", "offer", "signal", "demand", "adopt", "customer"}),
            uncertainty_keywords=frozenset({"uncertain", "unknown", "explore", "research", "test"}),
            default_factor_confidence=0.65,
        ),
        external_actor_model=ExternalActorModelConfig(
            level_rank={"low": 1.0, "medium": 2.0, "high": 3.0},
            stance_relevance_bias={
                "supportive": 0.4,
                "neutral": 0.0,
                "competitive": 0.7,
                "constraining": 0.0,
            },
            actor_type_keywords={
                "competitor": ("tool", "product", "automation", "platform"),
                "buyer_group": ("service", "offer", "pilot", "buyer", "market"),
                "partner": ("distribution", "integrate", "repeatable", "tool"),
                "regulator": ("approval", "workflow", "platform", "data"),
                "platform": ("automation", "tool", "platform"),
            },
            actor_type_relevance_bias={
                "competitor": 2.2,
                "buyer_group": 2.0,
                "partner": 1.5,
                "regulator": 1.6,
                "platform": 1.7,
            },
            actor_selection_limit=3,
            competitive_pressure_weights={"influence": 1.2, "responsiveness": 0.6},
            constraining_friction_weights={"influence": 1.1, "responsiveness": 0.7},
            supportive_ecosystem_weights={"influence": 1.1, "responsiveness": 0.6},
            neutral_friction_influence_multiplier=0.2,
            actor_type_pressure_bonus={"platform": 0.3},
            actor_type_friction_bonus={"regulator": 0.5},
            actor_type_support_bonus={"partner": 0.4},
            scenario_text_pressure_bonus={
                "service_or_offer_adoption_friction": 0.4,
                "tool_like_competition_pressure": 0.6,
                "research_like_ecosystem_support": 0.3,
            },
            response_intensity_influence_weight=2.0,
            response_intensity_responsiveness_weight=1.2,
            response_kind_intensity_offsets={
                "accelerate_competition": 0.0,
                "copy_positioning": -1.0,
                "demand_proof": -0.6,
                "open_distribution": -0.4,
                "watch_and_wait": -1.5,
            },
            response_effect_aggregate_multiplier=0.08,
            interaction_cycle_count=2,
            interaction_kind_multipliers={
                "competitive_countermove": 1.1,
                "partner_alignment": 0.95,
                "proof_pressure": 1.0,
                "signal_amplification": 0.9,
                "watcher_follow_on": 0.75,
            },
            interaction_effect_multipliers={
                "pressure_to_competition": 0.05,
                "constraint_to_adoption": 0.05,
                "support_to_ecosystem": 0.05,
            },
            interaction_volatility_multiplier=0.85,
            interaction_carryover_multiplier=0.2,
            interaction_prior_volatility_weight=0.08,
            interaction_cycle_decay=0.2,
        ),
        weights=ScoreWeightConfig(
            progress_base_confidence=0.35,
            progress_learning=0.2,
            progress_speed=0.2,
            progress_leverage=0.15,
            progress_risk_exposure=0.1,
            base_confidence_multiplier=10.0,
            learning_high_sensitivity_bonus=0.4,
            leverage_cash_penalty=0.15,
            reversibility_cash_penalty=0.15,
            time_to_signal_coordination_penalty=0.2,
            time_to_signal_fast_bonus=0.9,
            time_to_signal_slow_penalty=0.85,
            operator_coordination_multiplier=0.35,
            risk_high_sensitivity_penalty=1.2,
            risk_medium_sensitivity_penalty=0.7,
            risk_low_sensitivity_penalty=0.3,
            risk_burden_penalty=0.7,
            progress_role_throughput_penalty=0.18,
            time_to_signal_role_coordination_penalty=0.12,
            operator_load_role_review_penalty=0.2,
            risk_role_constraint_penalty=0.35,
            scenario_confidence_role_penalty=0.025,
        ),
        thresholds=ThresholdConfig(
            high_burden_threshold=7.0,
            dependency_threshold=6.0,
            low_assumption_confidence_threshold=0.65,
            favored_confidence_note_threshold=0.7,
            ranking_closeness_threshold=0.75,
            comparison_missing_info_threshold=0.75,
            reversibility_watch_threshold=5.0,
            scenario_confidence_floor=0.05,
            scenario_confidence_ceiling=0.95,
        ),
        bases=ScoreBaseConfig(
            time_to_signal=5.0,
            learning_value=4.5,
            long_term_leverage=4.0,
            reversibility=5.0,
        ),
    )


def scoring_config_to_dict(config: BranchScoringConfig) -> dict[str, Any]:
    data = asdict(config)
    # Sort keyword sets for stable artifact output.
    data["keywords"] = {
        key: sorted(value)
        for key, value in data["keywords"].items()
    }
    data["environment_model"]["delay_keywords"] = sorted(data["environment_model"]["delay_keywords"])
    data["environment_model"]["market_keywords"] = sorted(data["environment_model"]["market_keywords"])
    data["environment_model"]["uncertainty_keywords"] = sorted(data["environment_model"]["uncertainty_keywords"])
    data["external_actor_model"]["actor_type_keywords"] = {
        key: sorted(value)
        for key, value in data["external_actor_model"]["actor_type_keywords"].items()
    }
    return data


def scoring_config_from_dict(data: dict[str, Any]) -> BranchScoringConfig:
    keywords = data["keywords"]
    return BranchScoringConfig(
        keywords=KeywordSets(
            fast_signal=frozenset(keywords["fast_signal"]),
            slow_signal=frozenset(keywords["slow_signal"]),
            leverage=frozenset(keywords["leverage"]),
            learning=frozenset(keywords["learning"]),
            reversible=frozenset(keywords["reversible"]),
            lock_in=frozenset(keywords["lock_in"]),
        ),
        burdens=BurdenConfig(
            resource_burden=dict(data["burdens"]["resource_burden"]),
            default_burden=data["burdens"]["default_burden"],
        ),
        review_pressure=ReviewPressureConfig(
            operator_load_penalty=dict(data["review_pressure"]["operator_load_penalty"]),
            scenario_confidence_penalty=dict(data["review_pressure"]["scenario_confidence_penalty"]),
            default_operator_load_penalty=data["review_pressure"]["default_operator_load_penalty"],
            default_scenario_confidence_penalty=data["review_pressure"]["default_scenario_confidence_penalty"],
        ),
        role_model=RoleModelConfig(
            load_rank=dict(data["role_model"]["load_rank"]),
            coordination_mode_penalty=dict(data["role_model"]["coordination_mode_penalty"]),
            review_pressure_throughput_penalty=dict(data["role_model"]["review_pressure_throughput_penalty"]),
            default_role_confidence=data["role_model"]["default_role_confidence"],
            default_review_pressure_throughput_penalty=data["role_model"]["default_review_pressure_throughput_penalty"],
        ),
        environment_model=EnvironmentModelConfig(
            impact_rank=dict(data["environment_model"]["impact_rank"]),
            category_pressure_bias=dict(data["environment_model"]["category_pressure_bias"]),
            delay_keywords=frozenset(data["environment_model"]["delay_keywords"]),
            market_keywords=frozenset(data["environment_model"]["market_keywords"]),
            uncertainty_keywords=frozenset(data["environment_model"]["uncertainty_keywords"]),
            default_factor_confidence=data["environment_model"]["default_factor_confidence"],
        ),
        external_actor_model=ExternalActorModelConfig(
            level_rank=dict(data["external_actor_model"]["level_rank"]),
            stance_relevance_bias=dict(data["external_actor_model"]["stance_relevance_bias"]),
            actor_type_keywords={
                key: tuple(value)
                for key, value in data["external_actor_model"]["actor_type_keywords"].items()
            },
            actor_type_relevance_bias=dict(data["external_actor_model"]["actor_type_relevance_bias"]),
            actor_selection_limit=data["external_actor_model"]["actor_selection_limit"],
            competitive_pressure_weights=dict(data["external_actor_model"]["competitive_pressure_weights"]),
            constraining_friction_weights=dict(data["external_actor_model"]["constraining_friction_weights"]),
            supportive_ecosystem_weights=dict(data["external_actor_model"]["supportive_ecosystem_weights"]),
            neutral_friction_influence_multiplier=data["external_actor_model"]["neutral_friction_influence_multiplier"],
            actor_type_pressure_bonus=dict(data["external_actor_model"]["actor_type_pressure_bonus"]),
            actor_type_friction_bonus=dict(data["external_actor_model"]["actor_type_friction_bonus"]),
            actor_type_support_bonus=dict(data["external_actor_model"]["actor_type_support_bonus"]),
            scenario_text_pressure_bonus=dict(data["external_actor_model"]["scenario_text_pressure_bonus"]),
            response_intensity_influence_weight=data["external_actor_model"]["response_intensity_influence_weight"],
            response_intensity_responsiveness_weight=data["external_actor_model"]["response_intensity_responsiveness_weight"],
            response_kind_intensity_offsets=dict(data["external_actor_model"]["response_kind_intensity_offsets"]),
            response_effect_aggregate_multiplier=data["external_actor_model"]["response_effect_aggregate_multiplier"],
            interaction_cycle_count=data["external_actor_model"]["interaction_cycle_count"],
            interaction_kind_multipliers=dict(data["external_actor_model"]["interaction_kind_multipliers"]),
            interaction_effect_multipliers=dict(data["external_actor_model"]["interaction_effect_multipliers"]),
            interaction_volatility_multiplier=data["external_actor_model"]["interaction_volatility_multiplier"],
            interaction_carryover_multiplier=data["external_actor_model"]["interaction_carryover_multiplier"],
            interaction_prior_volatility_weight=data["external_actor_model"]["interaction_prior_volatility_weight"],
            interaction_cycle_decay=data["external_actor_model"]["interaction_cycle_decay"],
        ),
        weights=ScoreWeightConfig(**data["weights"]),
        thresholds=ThresholdConfig(**data["thresholds"]),
        bases=ScoreBaseConfig(**data["bases"]),
    )


def write_scoring_config(path: str | Path, config: BranchScoringConfig) -> None:
    Path(path).write_text(
        json.dumps(scoring_config_to_dict(config), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_scoring_config(path: str | Path) -> BranchScoringConfig:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Scoring config JSON document must be an object")
    return scoring_config_from_dict(data)
