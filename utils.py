"""Vector math and geometry helpers."""
from __future__ import annotations

import math
from typing import Tuple

Vec2 = Tuple[float, float]


def add(a: Vec2, b: Vec2) -> Vec2:
    return (a[0] + b[0], a[1] + b[1])


def sub(a: Vec2, b: Vec2) -> Vec2:
    return (a[0] - b[0], a[1] - b[1])


def scale(a: Vec2, s: float) -> Vec2:
    return (a[0] * s, a[1] * s)


def length(a: Vec2) -> float:
    return math.hypot(a[0], a[1])


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def segment_circle_intersect(p1: Vec2, p2: Vec2, center: Vec2, radius: float) -> bool:
    """Return True if line segment p1->p2 intersects a circle.

    Standard projection of (center-p1) onto (p2-p1), clamp to [0,1],
    measure distance from resulting closest-point to center.
    """
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    seg_len_sq = dx * dx + dy * dy
    if seg_len_sq == 0.0:
        # Degenerate segment: just point distance.
        ex = center[0] - p1[0]
        ey = center[1] - p1[1]
        return (ex * ex + ey * ey) <= radius * radius

    t = ((center[0] - p1[0]) * dx + (center[1] - p1[1]) * dy) / seg_len_sq
    t = clamp(t, 0.0, 1.0)
    closest_x = p1[0] + t * dx
    closest_y = p1[1] + t * dy
    ddx = center[0] - closest_x
    ddy = center[1] - closest_y
    return (ddx * ddx + ddy * ddy) <= radius * radius
