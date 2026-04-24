"""Execution Integration Layer package."""

from .builder import (
    build_execution_outcome_artifacts,
    build_execution_outcome_handoff,
    build_execution_proposal,
    build_execution_run_state,
)
from .contracts import (
    ApprovalRecord,
    ExecutionIntent,
    ExecutionOutcomeHandoff,
    ExecutionOutcomeSourceRefs,
    ExecutionProposal,
    SourceArtifactRefs,
)
from .fixtures import (
    build_example_execution_outcome_handoff,
    build_example_execution_proposal,
    build_example_execution_run_state,
)
from .json_schema import (
    build_execution_outcome_handoff_schema,
    build_execution_proposal_schema,
    build_execution_run_state_schema,
    write_schema_artifacts,
)

__all__ = [
    "ApprovalRecord",
    "ExecutionIntent",
    "ExecutionOutcomeHandoff",
    "ExecutionOutcomeSourceRefs",
    "ExecutionProposal",
    "SourceArtifactRefs",
    "build_execution_outcome_artifacts",
    "build_execution_outcome_handoff",
    "build_execution_proposal",
    "build_execution_run_state",
    "build_example_execution_outcome_handoff",
    "build_example_execution_proposal",
    "build_example_execution_run_state",
    "build_execution_outcome_handoff_schema",
    "build_execution_proposal_schema",
    "build_execution_run_state_schema",
    "write_schema_artifacts",
]
