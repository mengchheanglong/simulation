"""Phase 1 Friction Reduction: framework golden fixture validation.

Covers task 3.6 from `.kiro/specs/phase-1-friction-reduction/tasks.md`.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from simulation_layer.examples.frameworks import get_framework_names


GOLDENS_DIR = Path(__file__).resolve().parents[2] / "artifacts" / "goldens"


class TestFrameworkGoldensExist:
    """**Validates: Requirements 4.8**"""

    @pytest.mark.parametrize("name", list(get_framework_names()))
    def test_golden_fixture_exists(self, name):
        path = GOLDENS_DIR / f"example_framework_{name}.json"
        assert path.exists(), f"Missing golden: {path}"

    @pytest.mark.parametrize("name", list(get_framework_names()))
    def test_golden_is_valid_json(self, name):
        path = GOLDENS_DIR / f"example_framework_{name}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["framework_id"] == name
        assert isinstance(data["criteria"], list)
        assert len(data["criteria"]) >= 1
        assert data["aggregation_method"] == "weighted_sum"
        assert data["confidence_method"] == "assumption_weighted_confidence"
        assert "score_scale" in data

    @pytest.mark.parametrize("name", list(get_framework_names()))
    def test_golden_weights_sum_to_one(self, name):
        path = GOLDENS_DIR / f"example_framework_{name}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        total = sum(c["weight"] for c in data["criteria"])
        assert abs(total - 1.0) < 1e-9
