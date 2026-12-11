"""VS-05: two-link IK fixtures."""

from __future__ import annotations

import math

from video_harness.vector_ik import solve_two_link


def test_reachable_target_solves() -> None:
    result = solve_two_link((0, 0), (80, 40), 60, 60,
                            rest_upper_deg=90, rest_lower_relative_deg=0)
    assert result.reachable
    assert result.residual == 0.0
    assert result.elbow is not None and result.hand == (80, 40)
    assert result.upper_angle_deg is not None
    assert result.lower_angle_deg is not None
    assert not result.violations


def test_unreachable_target_is_reported_not_stretched() -> None:
    result = solve_two_link((0, 0), (300, 0), 60, 60)
    assert not result.reachable
    assert result.hand is not None
    assert abs(result.hand[0] - 120) < 1e-6
    assert result.residual == 180.0
    assert "beyond reach" in result.note


def test_inside_minimum_reach_is_unreachable() -> None:
    result = solve_two_link((0, 0), (1, 0), 60, 40)
    assert not result.reachable
    assert "minimum reach" in result.note


def test_joint_limit_conflict_rejected() -> None:
    result = solve_two_link((0, 0), (80, 40), 60, 60,
                            upper_limits=(0, 5))
    assert not result.reachable
    assert any("upper joint" in violation for violation in result.violations)


def test_near_singular_target_does_not_crash() -> None:
    result = solve_two_link((0, 0), (120, 0), 60, 60)
    assert result.reachable
    assert result.residual == 0.0
    assert result.elbow is not None


def test_elbow_orientation_changes_the_solution() -> None:
    up = solve_two_link((0, 0), (80, 40), 60, 60, elbow_up=True)
    down = solve_two_link((0, 0), (80, 40), 60, 60, elbow_up=False)
    assert up.reachable and down.reachable
    assert up.elbow is not None and down.elbow is not None
    assert up.elbow[1] != down.elbow[1]
    assert up.hand == down.hand == (80, 40)


def test_parent_translation_preserves_local_solution() -> None:
    a = solve_two_link((0, 0), (80, 40), 60, 60)
    b = solve_two_link((200, 100), (280, 140), 60, 60)
    assert a.reachable and b.reachable
    assert math.isclose(a.upper_angle_deg, b.upper_angle_deg, abs_tol=1e-6)
    assert math.isclose(a.lower_angle_deg, b.lower_angle_deg, abs_tol=1e-6)
