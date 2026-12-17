"""Tests for the articulated rider's two-link limb solver."""

import math

import pytest

from game.rider import _joint


@pytest.mark.parametrize(
    "start,end,upper,lower,bend",
    [
        ((0.0, 0.0), (100.0, 0.0), 60.0, 60.0, 1.0),
        ((10.0, 20.0), (75.0, 90.0), 80.0, 55.0, -1.0),
        ((200.0, 10.0), (340.0, 30.0), 78.0, 74.0, 1.0),
    ],
)
def test_joint_solver_preserves_bone_lengths(start, end, upper, lower, bend):
    joint = _joint(start, end, upper, lower, bend)
    assert math.hypot(joint[0] - start[0], joint[1] - start[1]) == pytest.approx(upper)
    assert math.hypot(end[0] - joint[0], end[1] - joint[1]) == pytest.approx(lower)
