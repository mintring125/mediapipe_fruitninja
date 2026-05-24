"""Threaded webcam capture so the game loop never blocks on cap.read()."""
from __future__ import annotations

import threading
import time
from typing import Optional

import cv2
import numpy as np


class CameraThread:
    """Background-thread webcam reader.

    Continuously calls VideoCapture.read() in a worker thread and exposes
    the *latest* frame to the consumer. The main game loop polls `read()`
    and never blocks on USB camera latency.
    """

    def __init__(self, cap: cv2.VideoCapture) -> None:
        self._cap = cap
        self._frame: Optional[np.ndarray] = None
        self._lock = threading.Lock()
        self._running = True
        # request a 1-frame internal buffer so the OS gives us the newest
        # frame (best-effort; some drivers ignore this)
        try:
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        except Exception:
            pass
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _loop(self) -> None:
        while self._running:
            ok, frame = self._cap.read()
            if not ok or frame is None:
                # transient camera glitch; back off slightly and retry
                time.sleep(0.005)
                continue
            with self._lock:
                self._frame = frame

    def read(self) -> Optional[np.ndarray]:
        """Return the most recent frame, or None if none captured yet."""
        with self._lock:
            return self._frame  # caller must not mutate it

    def stop(self) -> None:
        self._running = False
        try:
            self._thread.join(timeout=1.0)
        except Exception:
            pass
        try:
            self._cap.release()
        except Exception:
            pass
