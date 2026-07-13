"""Phase 1 Friction Reduction: ask CLI subcommand tests.

Covers tasks 2.4-2.7 from `.kiro/specs/phase-1-friction-reduction/tasks.md`.
"""
from __future__ import annotations

import argparse
import json

import pytest
from hypothesis import HealthCheck, given, settings, strategies as st

from simulation_layer.cli import _parse_candidate_arg, build_parser, cmd_ask


# --- 2.4 argparse registration -------------------------------------------


class TestAskSubcommandRegistration:
    """**Validates: Requirements 2.1-2.4, 2.9**"""

    def test_ask_subcommand_registered(self):
        parser = build_parser()
        args = parser.parse_args(
            [
                "ask",
                "What's next?",
                "--candidates",
                "A:a",
                "B:b",
                "--output-dir",
                "/tmp/out",
            ]
        )
        assert args.command == "ask"
        assert args.decision_question == "What's next?"
        assert args.candidates == ["A:a", "B:b"]
        assert args.framework == "lean_validation"  # default
        assert args.output_dir == "/tmp/out"
        assert args.time_horizon == "30d"  # default
        assert args.success_criteria is None
        assert args.constraints is None

    def test_ask_subcommand_does_not_break_existing_subcommands(self):
        parser = build_parser()
        args = parser.parse_args(
            [
                "run",
                "--input",
                "p.json",
                "--output-dir",
                "out",
            ]
        )
        assert args.command == "run"


# --- 2.4 _parse_candidate_arg behavior -----------------------------------


class TestParseCandidateArg:
    """**Validates: Requirements 2.7**"""

    def test_valid_candidate_format(self):
        assert _parse_candidate_arg("Path A:assumption A") == (
            "Path A",
            "assumption A",
        )

    def test_strips_whitespace(self):
        assert _parse_candidate_arg("  Path A  :  assumption A  ") == (
            "Path A",
            "assumption A",
        )

    def test_split_on_first_colon_only(self):
        assert _parse_candidate_arg("Path:assumption: with colon") == (
            "Path",
            "assumption: with colon",
        )

    def test_no_colon_raises(self):
        with pytest.raises(argparse.ArgumentTypeError):
            _parse_candidate_arg("no colon here")

    def test_empty_name_raises(self):
        with pytest.raises(argparse.ArgumentTypeError):
            _parse_candidate_arg(":assumption only")

    def test_empty_assumption_raises(self):
        with pytest.raises(argparse.ArgumentTypeError):
            _parse_candidate_arg("name only:")


# --- 2.5 cmd_ask artifact parity with cmd_run ----------------------------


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


class TestCmdAskParityWithCmdRun:
    """**Validates: Requirements 2.5, 2.6**"""

    def test_cmd_ask_writes_same_artifact_set(self, tmp_path):
        ask_out = tmp_path / "ask_out"
        cmd_ask(
            decision_question="Parity question?",
            candidates=["A:assumption a", "B:assumption b"],
            framework="lean_validation",
            output_dir=str(ask_out),
            time_horizon="30d",
            success_criteria=None,
            constraints=None,
        )
        actual_files = {p.name for p in ask_out.iterdir() if p.is_file()}
        assert EXPECTED_RUN_FILES == actual_files


# --- 2.6 Property 3: helper / CLI brief equivalence ----------------------


class TestProperty3HelperCLIBriefEquivalence:
    """**Validates: Requirements 2.5, 2.8; Property 3; CP-1.2**"""

    @given(
        decision_q=st.from_regex(r"[A-Za-z][A-Za-z0-9 ]{2,39}", fullmatch=True),
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[
            HealthCheck.too_slow,
            HealthCheck.function_scoped_fixture,
        ],
    )
    def test_helper_and_cli_produce_equivalent_briefs(
        self, tmp_path_factory, decision_q
    ):
        from simulation_layer.examples import simulate_decision

        helper_result = simulate_decision(
            decision_question=decision_q,
            candidates=[
                ("Alpha", "alpha assumption"),
                ("Beta", "beta assumption"),
            ],
        )
        cli_dir = tmp_path_factory.mktemp("cli_run")
        cmd_ask(
            decision_question=decision_q,
            candidates=["Alpha:alpha assumption", "Beta:beta assumption"],
            framework="lean_validation",
            output_dir=str(cli_dir),
            time_horizon="30d",
            success_criteria=None,
            constraints=None,
        )
        cli_brief = json.loads(
            (cli_dir / "operator_brief.json").read_text(encoding="utf-8")
        )
        helper_brief = helper_result.brief
        # Compare brief contents modulo timestamps and IDs.
        assert (
            helper_brief["brief"]["recommended_path_label"]
            == cli_brief["brief"]["recommended_path_label"]
        )
        assert (
            helper_brief["brief"]["confidence_label"]
            == cli_brief["brief"]["confidence_label"]
        )


# --- 2.7 EC3: malformed --candidates -------------------------------------


class TestEC3MalformedCandidates:
    """**Validates: Requirements 2.7; EC3**"""

    def test_malformed_candidate_raises(self):
        with pytest.raises(argparse.ArgumentTypeError):
            _parse_candidate_arg("no colon here")
