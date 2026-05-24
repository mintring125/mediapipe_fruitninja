"""MediaPipe hand tracking wrapper - supports up to two index fingertips."""
from __future__ import annotations

from typing import List, Optional, Tuple

import cv2
import mediapipe as mp
import numpy as np

Vec2 = Tuple[float, float]


class HandTracker:
    """Track up to two hands and expose smoothed index-fingertip positions.

    `process()` returns a 2-element list: each entry is either a (x, y)
    normalized coord pair (mirrored horizontally) or None when no hand
    occupies that slot. Slots are kept stable across frames by matching
    each detection to the slot whose previous position is closest.
    """

    INDEX_FINGER_TIP = 8
    TRACK_WIDTH = 480

    def __init__(self, smoothing: float = 0.65) -> None:
        self._hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=4,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.45,
            model_complexity=0,
        )
        self._smoothing = smoothing
        self._slots: List[Optional[Vec2]] = [None] * 4

    def process(self, frame_bgr: np.ndarray) -> List[Optional[Vec2]]:
        h, w = frame_bgr.shape[:2]
        if w > self.TRACK_WIDTH:
            scale = self.TRACK_WIDTH / w
            small = cv2.resize(
                frame_bgr,
                (self.TRACK_WIDTH, int(h * scale)),
                interpolation=cv2.INTER_AREA,
            )
        else:
            small = frame_bgr

        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self._hands.process(rgb)

        detections: List[Vec2] = []
        if results.multi_hand_landmarks:
            for hand in results.multi_hand_landmarks[:4]:
                tip = hand.landmark[self.INDEX_FINGER_TIP]
                detections.append((1.0 - tip.x, tip.y))

        self._slots = self._assign(detections)
        return self._slots

    def _assign(self, detections: List[Vec2]) -> List[Optional[Vec2]]:
        """Match new detections to existing slots by nearest neighbor + EMA-smooth."""
        a = self._smoothing
        num_slots = len(self._slots)
        if not detections:
            return [None] * num_slots

        prev = self._slots
        n_det = len(detections)
        assigned_det = [False] * n_det
        assigned_slot = [False] * num_slots
        pairs: List[Tuple[int, int]] = []  # (slot_idx, det_idx)

        # First pass: only match detections to slots that have a prev pos
        candidates: List[Tuple[float, int, int]] = []
        for si in range(num_slots):
            if prev[si] is None:
                continue
            sx, sy = prev[si]
            for di, (dx, dy) in enumerate(detections):
                d2 = (dx - sx) ** 2 + (dy - sy) ** 2
                candidates.append((d2, si, di))
        candidates.sort()
        for _, si, di in candidates:
            if assigned_slot[si] or assigned_det[di]:
                continue
            pairs.append((si, di))
            assigned_slot[si] = True
            assigned_det[di] = True

        # Second pass: assign any remaining detections to any free slot
        for di in range(n_det):
            if assigned_det[di]:
                continue
            for si in range(num_slots):
                if not assigned_slot[si]:
                    pairs.append((si, di))
                    assigned_slot[si] = True
                    assigned_det[di] = True
                    break

        # Build output with EMA smoothing per slot
        new_slots: List[Optional[Vec2]] = [None] * num_slots
        for si, di in pairs:
            dx, dy = detections[di]
            prev_pos = prev[si]
            if prev_pos is None:
                new_slots[si] = (dx, dy)
            else:
                new_slots[si] = (a * dx + (1 - a) * prev_pos[0],
                                 a * dy + (1 - a) * prev_pos[1])
        return new_slots

    def close(self) -> None:
        self._hands.close()
