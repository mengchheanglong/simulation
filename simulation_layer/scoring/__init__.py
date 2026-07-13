"""Scoring subpackage for deterministic evaluation configuration and engine logic."""

from importlib import import_module

__all__ = [
    "BranchComparisonEngine",
    "BranchScoringConfig",
    "BranchScoringPolicies",
    "EnvironmentModelConfig",
    "ExternalActorModelConfig",
    "RoleModelConfig",
    "build_default_branch_scoring_config",
    "evaluate_with_assumption_confidence_overrides",
    "load_scoring_config",
    "packet_with_assumption_confidence_overrides",
    "scoring_config_from_dict",
    "scoring_config_to_dict",
    "write_scoring_config",
]

_MODULE_BY_EXPORT = {
    "BranchComparisonEngine": ".engine",
    "BranchScoringConfig": ".config",
    "BranchScoringPolicies": ".policies",
    "EnvironmentModelConfig": ".config",
    "ExternalActorModelConfig": ".config",
    "RoleModelConfig": ".config",
    "build_default_branch_scoring_config": ".config",
    "evaluate_with_assumption_confidence_overrides": ".sensitivity",
    "load_scoring_config": ".config",
    "packet_with_assumption_confidence_overrides": ".sensitivity",
    "scoring_config_from_dict": ".config",
    "scoring_config_to_dict": ".config",
    "write_scoring_config": ".config",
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
