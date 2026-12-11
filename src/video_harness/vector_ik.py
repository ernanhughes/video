"""VS-05: deterministic 2D two-link inverse kinematics.

Solves target-directed limb motion with explicit segment lengths, orientation
and optional joint limits. Unreachable targets are reported, never stretched.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class IKResult:
    reachable: bool
    origin: tuple[float, float]
    target: tuple[float, float]
    elbow: tuple[float, float] | None
    hand: tuple[float, float] | None
    residual: float | None
    upper_angle_deg: float | None
    lower_angle_deg: float | None
    violations: list[str] = field(default_factory=list)
    note: str = ""


def distance(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(b[0] - a[0], b[1] - a[1])


def solve_two_link(
    origin: tuple[float, float],
    target: tuple[float, float],
    upper_length: float,
    lower_length: float,
    *,
    elbow_up: bool = True,
    upper_limits: tuple[float, float] | None = None,
    lower_limits: tuple[float, float] | None = None,
    rest_upper_deg: float = 90.0,
    rest_lower_deg: float = 90.0,
    rest_lower_relative_deg: float = 0.0,
    tolerance: float = 1.0,
) -> IKResult:
    """Solve a planar two-link chain.

    Angles are degrees measured in SVG coordinates (positive clockwise).
    Joint rotations are returned relative to the supplied rest directions.
    """
    if upper_length <= 0 or lower_length <= 0:
        raise ValueError("segment lengths must be positive")
    ox, oy = origin
    tx, ty = target
    dx, dy = tx - ox, ty - oy
    d = math.hypot(dx, dy)
    max_reach = upper_length + lower_length
    min_reach = abs(upper_length - lower_length)
    note = ""
    reachable = True
    if d > max_reach:
        reachable = False
        note = f"target beyond reach ({d:.2f} > {max_reach:.2f})"
        scale = max_reach / d if d else 1.0
        tx, ty = ox + dx * scale, oy + dy * scale
        dx, dy, d = tx - ox, ty - oy, max_reach
    elif d < min_reach:
        reachable = False
        note = f"target inside minimum reach ({d:.2f} < {min_reach:.2f})"
        scale = min_reach / d if d else 1.0
        tx, ty = ox + dx * scale, oy + dy * scale
        dx, dy, d = tx - ox, ty - oy, min_reach
    if d == 0:
        return IKResult(False, origin, target, None, None, None, None, None,
                        note="coincident origin and target")
    base = math.atan2(dy, dx)
    along = (upper_length ** 2 - lower_length ** 2 + d ** 2) / (2 * d)
    height_sq = upper_length ** 2 - along ** 2
    if height_sq < 0:
        height_sq = 0.0
    height = math.sqrt(height_sq)
    sign = 1.0 if elbow_up else -1.0
    ex = ox + along * math.cos(base) - sign * height * math.sin(base)
    ey = oy + along * math.sin(base) + sign * height * math.cos(base)
    upper_world = math.degrees(math.atan2(ey - oy, ex - ox))
    lower_world = math.degrees(math.atan2(ty - ey, tx - ex))
    upper_local = upper_world - rest_upper_deg
    lower_local = lower_world - upper_world - rest_lower_relative_deg
    violations: list[str] = []
    if upper_limits and not (upper_limits[0] <= upper_local <= upper_limits[1]):
        violations.append(
            f"upper joint {upper_local:.1f} outside {upper_limits}")
    if lower_limits and not (lower_limits[0] <= lower_local <= lower_limits[1]):
        violations.append(
            f"lower joint {lower_local:.1f} outside {lower_limits}")
    residual = distance((tx, ty), (ox + dx, oy + dy))
    if not reachable:
        residual = distance((ox + dx, oy + dy), target)
    else:
        residual = 0.0
    return IKResult(
        reachable=reachable and not violations,
        origin=origin, target=target, elbow=(ex, ey), hand=(tx, ty),
        residual=round(residual, 3),
        upper_angle_deg=round(upper_local, 3),
        lower_angle_deg=round(lower_local, 3),
        violations=violations, note=note,
    )
