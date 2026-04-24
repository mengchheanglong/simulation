"""Modeling subpackage for simulation behavior and copied-state projections."""

from importlib import import_module

__all__ = [
    "ActorRelationshipGraphModel",
    "ActorSocietyModel",
    "CandidatePlanInput",
    "EnvironmentModel",
    "ExternalActorModel",
    "RoleInteractionModel",
    "ShadowExecutionModel",
    "build_scenarios",
    "build_simulation_packet_from_candidates",
    "canonicalize_scenario_id",
    "normalize_candidate_plan",
]

_MODULE_BY_EXPORT = {
    "ActorRelationshipGraphModel": ".actor_relationship_graph",
    "ActorSocietyModel": ".actor_society",
    "CandidatePlanInput": ".scenario_builder",
    "EnvironmentModel": ".environment_model",
    "ExternalActorModel": ".external_actor_model",
    "RoleInteractionModel": ".role_model",
    "ShadowExecutionModel": ".shadow_execution",
    "build_scenarios": ".scenario_builder",
    "build_simulation_packet_from_candidates": ".scenario_builder",
    "canonicalize_scenario_id": ".scenario_builder",
    "normalize_candidate_plan": ".scenario_builder",
}


def __getattr__(name: str):
    module_name = _MODULE_BY_EXPORT.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = import_module(module_name, __name__)
    value = getattr(module, name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(list(globals().keys()) + __all__)
