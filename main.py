"""Entry point: camera + MediaPipe + pygame game loop."""
from __future__ import annotations

import ctypes
import sys
import time
from typing import Optional

import cv2
import numpy as np
import pygame

from camera import CameraThread
from game import Game, GameState
from hand_tracker import HandTracker

# Logical render resolution. pygame.SCALED scales this up to the actual
# (maximized) window while keeping game math at this fixed size, so
# physics/spawn positions remain consistent regardless of monitor.
SCREEN_W, SCREEN_H = 1280, 720
TARGET_FPS = 60

CAM_W, CAM_H = 960, 540


def cv2_frame_to_surface(frame_bgr: np.ndarray, size: tuple) -> pygame.Surface:
    flipped = cv2.flip(frame_bgr, 1)
    rgb = cv2.cvtColor(flipped, cv2.COLOR_BGR2RGB)
    if rgb.shape[1] != size[0] or rgb.shape[0] != size[1]:
        rgb = cv2.resize(rgb, size, interpolation=cv2.INTER_LINEAR)
    return pygame.image.frombuffer(rgb.tobytes(), size, "RGB")


def open_camera() -> Optional[cv2.VideoCapture]:
    for backend in (cv2.CAP_DSHOW, cv2.CAP_ANY):
        cap = cv2.VideoCapture(0, backend)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)
            cap.set(cv2.CAP_PROP_FPS, 30)
            return cap
        cap.release()
    return None


def maximize_window_windows() -> None:
    """Best-effort: ask Windows to maximize the SDL window.

    Pygame/SDL has no portable "maximize" flag, so on Windows we call
    ShowWindow(hwnd, SW_MAXIMIZE). Silently no-ops if the platform or
    handle isn't available.
    """
    try:
        info = pygame.display.get_wm_info()
        hwnd = info.get("window") if isinstance(info, dict) else None
        if hwnd:
            SW_MAXIMIZE = 3
            ctypes.windll.user32.ShowWindow(hwnd, SW_MAXIMIZE)
    except Exception:
        pass


def main() -> int:
    pygame.init()
    pygame.display.set_caption("프루트 닌자 - MediaPipe 손가락 게임")
    # RESIZABLE + SCALED: the window can be maximized while game logic
    # stays at 1280x720 (pygame upscales/letterboxes automatically).
    screen = pygame.display.set_mode(
        (SCREEN_W, SCREEN_H),
        pygame.RESIZABLE | pygame.SCALED,
        vsync=1,
    )
    maximize_window_windows()
    clock = pygame.time.Clock()

    cap = open_camera()
    if cap is None:
        print("오류: 웹캠(0번 장치)을 열 수 없습니다.", file=sys.stderr)
        pygame.quit()
        return 1
    camera = CameraThread(cap)

    tracker = HandTracker(smoothing=0.65)
    game = Game(SCREEN_W, SCREEN_H)
    fps_font = pygame.font.SysFont(
        "malgungothic,applesdgothicneo,nanumgothic,arial", 14)

    t0 = time.monotonic()
    while camera.read() is None and time.monotonic() - t0 < 3.0:
        time.sleep(0.02)

    last_t = time.monotonic()
    running = True
    try:
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r and game.state is GameState.GAME_OVER:
                        game.reset(game.game_mode)

            frame = camera.read()
            if frame is None:
                clock.tick(TARGET_FPS)
                continue

            fingertips = tracker.process(frame)
            bg_surface = cv2_frame_to_surface(frame, (SCREEN_W, SCREEN_H))

            now = time.monotonic()
            dt = min(0.05, now - last_t)
            last_t = now

            game.update(dt, fingertips)
            game.draw(screen, bg_surface)

            fps = clock.get_fps()
            fps_text = fps_font.render(f"FPS: {fps:0.0f}", True, (230, 230, 230))
            screen.blit(fps_text, (SCREEN_W - 70, SCREEN_H - 22))

            pygame.display.flip()
            clock.tick(TARGET_FPS)
    finally:
        try:
            tracker.close()
        except Exception:
            pass
        camera.stop()
        pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
