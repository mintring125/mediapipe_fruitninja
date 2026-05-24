"""Fingertip trail - fades over time, used for both rendering and slice detection."""
from __future__ import annotations

import time
from collections import deque
from typing import Deque, Iterator, Tuple

import pygame

from utils import Vec2


class Trail:
    """Ring buffer of recent fingertip positions with timestamps.

    Older than `lifetime` are dropped on each update.
    """

    def __init__(self, max_points: int = 24, lifetime: float = 0.22) -> None:
        self._points: Deque[Tuple[Vec2, float]] = deque(maxlen=max_points)
        self.lifetime = lifetime

    def add(self, point: Vec2) -> None:
        self._points.append((point, time.monotonic()))

    def clear(self) -> None:
        self._points.clear()

    def prune(self) -> None:
        now = time.monotonic()
        while self._points and now - self._points[0][1] > self.lifetime:
            self._points.popleft()

    def segments(self) -> Iterator[Tuple[Vec2, Vec2]]:
        pts = list(self._points)
        for i in range(1, len(pts)):
            yield pts[i - 1][0], pts[i][0]

    def draw(self, surface: pygame.Surface, base_color: Tuple[int, int, int] = (255, 200, 50)) -> None:
        pts = list(self._points)
        if len(pts) < 2:
            return
        now = time.monotonic()
        for i in range(1, len(pts)):
            p1, t1 = pts[i - 1]
            p2, t2 = pts[i]
            age = now - t2
            alpha = max(0.0, 1.0 - age / self.lifetime)
            if alpha <= 0:
                continue
            thickness = max(2, int(12 * alpha))
            # white-hot core at the tip, fading to base_color at the tail
            color = (
                int(255 * alpha + base_color[0] * (1 - alpha)),
                int(255 * alpha + base_color[1] * (1 - alpha)),
                int(255 * alpha + base_color[2] * (1 - alpha)),
            )
            color = tuple(max(0, min(255, v)) for v in color)
            pygame.draw.line(surface, color, p1, p2, thickness)
