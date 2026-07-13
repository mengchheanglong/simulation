"""Phase 1 Friction Reduction: README content tests.

Covers task 5.4 from `.kiro/specs/phase-1-friction-reduction/tasks.md`.
"""
from __future__ import annotations

from pathlib import Path


README = Path(__file__).resolve().parents[2] / "README.md"


class TestREADMEContent:
    """**Validates: Requirements 5.1, 5.2, 5.4, 5.5, 5.7, 5.8**"""

    def test_no_shadow_decision_system_phrase(self):
        text = README.read_text(encoding="utf-8")
        assert "shadow decision system" not in text.lower()

    def test_problem_statement_in_first_paragraphs(self):
        text = README.read_text(encoding="utf-8")
        first_1500_chars = text[:1500]
        assert "assumption" in first_1500_chars.lower()
        assert "calibrat" in first_1500_chars.lower()

    def test_five_minute_path_in_opening(self):
        text = README.read_text(encoding="utf-8")
        first_2000_chars = text[:2000]
        assert "ask" in first_2000_chars.lower()
        assert "operator_brief" in first_2000_chars.lower()

    def test_links_to_architecture_docs(self):
        text = README.read_text(encoding="utf-8")
        assert "AGENTS.md" in text
        assert "START_HERE.md" in text
