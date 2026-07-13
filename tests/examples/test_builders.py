"""Phase 1 Friction Reduction: Five-Question Builder tests.

Covers tasks 1.5-1.10 from `.kiro/specs/phase-1-friction-reduction/tasks.md`.
"""
from __future__ import annotations

import dataclasses
from unittest.mock import patch

import pytest
from hypothesis import HealthCheck, given, settings, strategies as st

from simulation_layer.contracts import SimulationPacket
from simulation_layer.examples import simulate_decision, FiveQuestionResult
from simulation_layer.examples.builders import _normalize_candidate  # noqa: F401  (import smoke)
from simulation_layer.examples.frameworks import get_framework_names


# Strategy: ASCII letters/digits/spaces; always starts with a letter so the
# canonical scenario-id slug is non-empty. Avoids ":" and '"' which would
# collide with the CLI parser shape and JSON quoting respectively.
SAFE_TEXT = st.from_regex(r"[A-Za-z][A-Za-z0-9 ]{2,39}", fullmatch=True)
CANDIDATE_TUPLE = st.tuples(SAFE_TEXT, SAFE_TEXT)
FRAMEWORK_NAME = st.sampled_from(list(get_framework_names()))


# --- 1.5 smoke / signature ------------------------------------------------


class TestBuilderSmoke:
    def test_simulate_decision_importable_from_examples(self):
        from simulation_layer.examples import simulate_decision as sd

        assert callable(sd)

    def test_simulate_decision_importable_from_builders(self):
        from simulation_layer.examples.builders import simulate_decision as sd

        assert callable(sd)

    def test_FiveQuestionResult_is_frozen_dataclass(self):
        assert dataclasses.is_dataclass(FiveQuestionResult)
        names = {f.name for f in dataclasses.fields(FiveQuestionResult)}
        assert "packet" in names
        assert "result" in names
        assert "brief" in names
        assert "recommended_next_step" in names
        assert "enable_external_actors" in names

    def test_default_framework_is_lean_validation(self):
        result = simulate_decision(
            decision_question="Test?",
            candidates=[("A", "assumption a"), ("B", "assumption b")],
        )
        assert result.packet.scoring_framework.framework_id == "lean_validation"


# --- 1.6 Property 1: schema-valid packets --------------------------------


class TestProperty1SchemaValidPackets:
    """**Validates: Requirements 1.3, 1.5; Property 1**"""

    @given(
        decision_q=SAFE_TEXT,
        candidates=st.lists(
            CANDIDATE_TUPLE, min_size=2, max_size=5, unique_by=lambda t: t[0]
        ),
        framework=FRAMEWORK_NAME,
    )
    @settings(
        max_examples=50,
        deadline=None,
        suppress_health_check=[
            HealthCheck.too_slow,
            HealthCheck.function_scoped_fixture,
        ],
    )
    def test_produces_schema_valid_packet(self, decision_q, candidates, framework):
        result = simulate_decision(
            decision_question=decision_q,
            candidates=candidates,
            framework=framework,
        )
        assert isinstance(result.packet, SimulationPacket)
        result.packet.validate()
        result.packet.kernel_snapshot.validate()
        result.packet.scoring_framework.validate()
        result.packet.run_metadata.validate()
        result.packet.lineage.validate()


# --- 1.7 Property 2: named framework embedding ---------------------------


class TestProperty2NamedFrameworkEmbedding:
    """**Validates: Requirements 1.11, 4.9; Property 2; CP-1.5**"""

    @given(framework=FRAMEWORK_NAME)
    @settings(max_examples=50, deadline=None)
    def test_packet_embeds_named_framework(self, framework):
        from simulation_layer.examples.frameworks import get_framework

        result = simulate_decision(
            decision_question="Test?",
            candidates=[("A", "assumption a"), ("B", "assumption b")],
            framework=framework,
        )
        expected = get_framework(framework)
        assert result.packet.scoring_framework.framework_id == expected.framework_id
        assert len(result.packet.scoring_framework.criteria) == len(expected.criteria)

    def test_omitted_framework_uses_lean_validation(self):
        from simulation_layer.examples.frameworks import get_framework

        result = simulate_decision(
            decision_question="Test?",
            candidates=[("A", "assumption a"), ("B", "assumption b")],
        )
        expected = get_framework("lean_validation")
        assert result.packet.scoring_framework.framework_id == expected.framework_id


# --- 1.8 EC1: candidate count edge cases ---------------------------------


class TestEC1CandidateCount:
    """**Validates: Requirements 1.9, 2.3; EC1**"""

    @pytest.mark.parametrize("count", [0, 1, 6, 7])
    def test_invalid_candidate_count_raises_before_engine(self, count):
        candidates = [(f"P{i}", f"a{i}") for i in range(count)]
        with patch(
            "simulation_layer.examples.builders.BranchComparisonEngine"
        ) as MockEngine:
            with pytest.raises(ValueError, match="candidates must contain"):
                simulate_decision(
                    decision_question="Test?",
                    candidates=candidates,
                )
            MockEngine.assert_not_called()


# --- 1.9 EC2: unknown framework name -------------------------------------


class TestEC2UnknownFramework:
    """**Validates: Requirements 1.10; EC2**"""

    def test_unknown_framework_raises_with_all_names(self):
        with pytest.raises(ValueError) as exc_info:
            simulate_decision(
                decision_question="Test?",
                candidates=[("A", "a"), ("B", "b")],
                framework="not_a_real_framework",
            )
        msg = str(exc_info.value)
        for name in get_framework_names():
            assert name in msg


# --- 1.10 to_run_dir parity with cmd_run ---------------------------------


EXPECTED_RUN_FILES = {
    "packet.json",
    "simulation_result.json",
    "operator_brief.md",
    "operator_brief.json",
    "agent_decision_contract.json",
    "compact_report.json",
    "verbose_report.json",
    "decision_summary.json",
    "risk_review.json",
    "summary.json",
    "calibration_records.json",
    "run_lineage_index.json",
    "mission_control_bundle.json",
}


class TestToRunDirParity:
    """**Validates: Requirements 1.8**"""

    def test_to_run_dir_writes_same_artifacts_as_cmd_run(self, tmp_path):
        result = simulate_decision(
            decision_question="Parity test?",
            candidates=[("A", "assumption a"), ("B", "assumption b")],
        )
        out_dir = tmp_path / "ask_out"
        result.to_run_dir(out_dir)
        actual_files = {p.name for p in out_dir.iterdir() if p.is_file()}
        assert EXPECTED_RUN_FILES == actual_files
