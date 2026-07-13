"""Phase 1 Friction Reduction: Named scoring framework tests.

Covers tasks 3.4-3.5 from `.kiro/specs/phase-1-friction-reduction/tasks.md`.
"""
from __future__ import annotations

import math

from hypothesis import given, settings, strategies as st

from simulation_layer.examples.frameworks import get_framework, get_framework_names


# --- 3.4 Property 8: each framework satisfies validate() -----------------


class TestProperty8FrameworkValidates:
    """**Validates: Requirements 4.6, 4.7; Property 8; CP-1.3**"""

    @given(name=st.sampled_from(list(get_framework_names())))
    @settings(max_examples=20, deadline=None)
    def test_each_framework_validates(self, name):
        framework = get_framework(name)
        framework.validate()  # should not raise
        total = sum(c.weight for c in framework.criteria)
        assert math.isclose(total, 1.0, abs_tol=1e-9)
        assert framework.score_scale.min < framework.score_scale.max


# --- 3.5 Relative-weight assertions and instance freshness ---------------


class TestRelativeWeights:
    """**Validates: Requirements 4.2, 4.3, 4.4, 4.5**"""

    @staticmethod
    def _weight_of(framework, criterion_id):
        for c in framework.criteria:
            if c.criterion_id == criterion_id:
                return c.weight
        return 0.0

    @staticmethod
    def _default_v0():
        from simulation_layer.examples.framework_examples import (
            build_default_framework,
        )

        return build_default_framework()

    def test_lean_validation_emphasizes_time_to_signal_and_learning_value(self):
        lean = get_framework("lean_validation")
        default = self._default_v0()
        lean_emphasis = self._weight_of(lean, "time_to_signal") + self._weight_of(
            lean, "learning_value"
        )
        default_emphasis = self._weight_of(
            default, "time_to_signal"
        ) + self._weight_of(default, "learning_value")
        assert lean_emphasis > default_emphasis

    def test_enterprise_rollout_emphasizes_reversibility_and_risk_exposure(self):
        ent = get_framework("enterprise_rollout")
        default = self._default_v0()
        ent_emphasis = self._weight_of(ent, "reversibility") + self._weight_of(
            ent, "risk_exposure"
        )
        default_emphasis = self._weight_of(
            default, "reversibility"
        ) + self._weight_of(default, "risk_exposure")
        assert ent_emphasis > default_emphasis

    def test_research_priority_emphasizes_learning_value_and_progress(self):
        res = get_framework("research_priority")
        default = self._default_v0()
        res_emphasis = self._weight_of(res, "learning_value") + self._weight_of(
            res, "progress"
        )
        default_emphasis = self._weight_of(
            default, "learning_value"
        ) + self._weight_of(default, "progress")
        assert res_emphasis > default_emphasis

    def test_hire_decision_has_team_fit_confidence(self):
        hire = get_framework("hire_decision")
        team_fit = next(
            (c for c in hire.criteria if c.criterion_id == "team_fit_confidence"),
            None,
        )
        assert team_fit is not None
        assert team_fit.direction == "higher_is_better"


class TestFreshInstances:
    """**Validates: Requirements 4.6**"""

    def test_get_framework_returns_fresh_instances(self):
        a = get_framework("lean_validation")
        b = get_framework("lean_validation")
        assert a is not b
        assert a.criteria is not b.criteria
