"""Game state, scoring, combos, spawning, draw."""
from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass
from enum import Enum, auto
from typing import List, Optional, Tuple

import pygame

from fruit import Fruit, FruitHalf, make_fruit, make_halves
from particle import ParticleSystem
from trail import Trail
from utils import Vec2, segment_circle_intersect
from sound import SoundManager


class GameState(Enum):
    START_MENU = auto()
    COUNTDOWN = auto()
    PLAYING = auto()
    GAME_OVER = auto()


@dataclass
class FloatingText:
    x: float
    y: float
    text: str
    color: Tuple[int, int, int]
    vx: float
    vy: float
    life: float
    max_life: float
    size: int
    is_bold: bool = True


class MenuButton:
    def __init__(self, x: float, y: float, r: float, text: str, subtext: str, mode: str, color: Tuple[int, int, int]):
        self.x = x
        self.y = y
        self.r = r
        self.text = text
        self.subtext = subtext
        self.mode = mode
        self.color = color


NUM_HANDS = 4


class Game:
    GRAVITY = 1200.0
    COMBO_WINDOW = 0.5
    ROUND_DURATION = 30.0   # seconds per round
    
    _MIN_SLICE_DIST_SQ = 12.25  # 3.5 px

    def __init__(self, screen_w: int, screen_h: int) -> None:
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.fruits: List[Fruit] = []
        self.halves: List[FruitHalf] = []
        self.particles = ParticleSystem(gravity=900.0)
        self.trails: List[Trail] = [Trail() for _ in range(NUM_HANDS)]
        
        self.state = GameState.COUNTDOWN
        self.game_mode = "coop"  # "solo", "coop", "versus"
        self.countdown_timer = 5.0
        self.countdown_last_seconds = 5
        
        self.score = 0
        self.score_p1 = 0
        self.score_p2 = 0
        self.high_score = 0
        
        self.game_timer = self.ROUND_DURATION
        
        self._next_spawn = time.monotonic() + 0.8
        self._frenzy_next_spawn = 0.0
        
        self.slice_times_shared: List[float] = []
        self.slice_times_p: List[List[float]] = [[], []]
        self.combo_flash: Tuple[int, float, int] = (0, 0.0, 0)  # count, time, player_id
        
        # Buff timers
        self.freeze_timer = 0.0
        self.frenzy_timer = 0.0
        self.boss_hit_flash = 0.0
        
        # Screen shake
        self.shake_timer = 0.0
        self.shake_intensity = 0.0
        self.shake_offset_x = 0
        self.shake_offset_y = 0
        
        # Stun timers for versus mode
        self.stuntimes = [0.0] * NUM_HANDS
        
        self.popups: List[FloatingText] = []
        self._prev_tips: List[Optional[Vec2]] = [None for _ in range(NUM_HANDS)]
        
        # Buffer surface for screen shake
        self.game_surface = pygame.Surface((self.screen_w, self.screen_h))
        
        # Buttons
        self.menu_buttons = [
            MenuButton(300, 460, 110, "1인 플레이", "30초 고득점 도전", "solo", (230, 70, 70)),
            MenuButton(640, 460, 110, "협동 파티", "시간 연장 & 합산", "coop", (230, 180, 50)),
            MenuButton(980, 460, 110, "대결 매치", "1대1 검기 경쟁", "versus", (50, 150, 230))
        ]
        
        self.game_over_buttons = [
            MenuButton(640, 580, 110, "다시 하기", "협동 모드 재시작", "restart", (80, 220, 100))
        ]
        
        # Fonts
        pygame.font.init()
        kor_font = "malgungothic,applesdgothicneo,nanumgothic,nanumbarungothic,arial"
        self._font_huge = pygame.font.SysFont(kor_font, 90, bold=True)
        self._font_big = pygame.font.SysFont(kor_font, 64, bold=True)
        self._font = pygame.font.SysFont(kor_font, 36, bold=True)
        self._font_small = pygame.font.SysFont(kor_font, 22, bold=True)
        self._font_tiny = pygame.font.SysFont(kor_font, 16, bold=True)
        
        self.sounds = SoundManager()
        self.sounds.play_bgm("normal")

    def reset(self, mode: str = "coop") -> None:
        self.fruits.clear()
        self.halves.clear()
        self.particles.particles.clear()
        for t in self.trails:
            t.clear()
            
        self.game_mode = mode
        self.score = 0
        self.score_p1 = 0
        self.score_p2 = 0
        
        self.state = GameState.COUNTDOWN
        self.countdown_timer = 5.0
        self.countdown_last_seconds = 5
        self.game_timer = self.ROUND_DURATION
        self._next_spawn = time.monotonic() + 0.8
        self._frenzy_next_spawn = 0.0
        
        self.slice_times_shared.clear()
        self.slice_times_p = [[], []]
        self.combo_flash = (0, 0.0, 0)
        
        self.freeze_timer = 0.0
        self.frenzy_timer = 0.0
        self.boss_hit_flash = 0.0
        self.shake_timer = 0.0
        self.shake_intensity = 0.0
        self.shake_offset_x = 0
        self.shake_offset_y = 0
        
        self.stuntimes = [0.0] * NUM_HANDS
        self.popups.clear()
        self._prev_tips = [None for _ in range(NUM_HANDS)]
        
        self.sounds.play_bgm("normal")

    def go_to_menu(self) -> None:
        self.reset("coop")

    def shake_screen(self, intensity: float, duration: float) -> None:
        self.shake_intensity = max(self.shake_intensity, intensity)
        self.shake_timer = max(self.shake_timer, duration)

    def spawn_popup(self, pos: Tuple[float, float], text: str, color: Tuple[int, int, int], scale: float = 1.0) -> None:
        size = int(28 * scale)
        self.popups.append(FloatingText(
            x=pos[0],
            y=pos[1],
            text=text,
            color=color,
            vx=random.uniform(-40, 40),
            vy=random.uniform(-120, -80),
            life=0.9,
            max_life=0.9,
            size=size
        ))

    def award_score(self, points: int, player_id: int) -> None:
        if self.game_mode == "versus":
            if player_id in (0, 1):
                self.score_p1 = max(0, self.score_p1 + points)
            else:
                self.score_p2 = max(0, self.score_p2 + points)
        else:
            self.score = max(0, self.score + points)

    def _maybe_spawn(self) -> None:
        now = time.monotonic()
        
        # If boss is active, delay next spawn
        is_boss_active = any(f.kind.name in ("giant_watermelon", "giant_banana", "giant_apple") and not f.sliced for f in self.fruits)
        if is_boss_active:
            self._next_spawn = now + 1.5
            self._frenzy_next_spawn = now + 1.5
            return
            
        # Frenzy spawning logic
        if self.frenzy_timer > 0:
            if now < self._frenzy_next_spawn:
                return
            
            side = random.choice(["left", "right"])
            from fruit import FRUIT_KINDS, HOURGLASS_KIND, GOLDEN_APPLE_KIND
            kind = random.choice(FRUIT_KINDS)
            if random.random() < 0.12:
                kind = GOLDEN_APPLE_KIND
            elif self.game_mode == "coop" and random.random() < 0.06:
                kind = HOURGLASS_KIND
                
            gravity = 1200.0
            flight_time = random.uniform(1.3, 1.7)
            
            if side == "left":
                x = -40
                y = random.uniform(self.screen_h * 0.3, self.screen_h * 0.7)
                target_x = random.uniform(self.screen_w * 0.4, self.screen_w * 0.85)
                target_y = random.uniform(80, self.screen_h * 0.4)
            else:
                x = self.screen_w + 40
                y = random.uniform(self.screen_h * 0.3, self.screen_h * 0.7)
                target_x = random.uniform(self.screen_w * 0.15, self.screen_w * 0.6)
                target_y = random.uniform(80, self.screen_h * 0.4)
                
            vx = (target_x - x) / flight_time
            vy = (target_y - y - 0.5 * gravity * flight_time * flight_time) / flight_time
            
            fruit = Fruit(x, y, vx, vy, kind)
            if fruit.kind.name in ("giant_watermelon", "giant_banana", "giant_apple"):
                self.sounds.play("alarm")
                boss_korean_name = "왕수박" if fruit.kind.name == "giant_watermelon" else ("왕바나나" if fruit.kind.name == "giant_banana" else "왕사과")
                self.spawn_popup((self.screen_w // 2, self.screen_h // 2 - 100), f"🚨 거대 {boss_korean_name} 출현! 🚨", (255, 50, 50), scale=1.8)
                self.shake_screen(15.0, 0.4)
                
            self.fruits.append(fruit)
            self._frenzy_next_spawn = now + random.uniform(0.18, 0.32)
            return

        # Normal Spawning Logic
        if now < self._next_spawn:
            return
            
        elapsed = self.ROUND_DURATION - self.game_timer
        rate_low = max(0.35, 1.0 - elapsed * 0.02)
        rate_high = max(0.6, 1.5 - elapsed * 0.025)
        
        burst_chance = min(0.6, 0.2 + elapsed * 0.015)
        n = 1
        if random.random() < burst_chance:
            n = 2 if random.random() < 0.85 else 3
            
        allow_bomb = elapsed >= 3.0
        
        for _ in range(n):
            specific_kind = None
            if self.game_mode == "coop" and random.random() < 0.12:
                from fruit import HOURGLASS_KIND
                specific_kind = HOURGLASS_KIND
                
            x = random.uniform(self.screen_w * 0.12, self.screen_w * 0.88)
            fruit = make_fruit(x, self.screen_h, allow_bomb, self.screen_w, specific_kind)
            if fruit.kind.name in ("giant_watermelon", "giant_banana", "giant_apple"):
                self.sounds.play("alarm")
                boss_korean_name = "왕수박" if fruit.kind.name == "giant_watermelon" else ("왕바나나" if fruit.kind.name == "giant_banana" else "왕사과")
                self.spawn_popup((self.screen_w // 2, self.screen_h // 2 - 100), f"🚨 거대 {boss_korean_name} 출현! 🚨", (255, 50, 50), scale=1.8)
                self.shake_screen(15.0, 0.4)
                
            self.fruits.append(fruit)
            
        self._next_spawn = now + random.uniform(rate_low, rate_high)

    def _slice_fruits(self, trail: Trail, fingertip: Optional[Vec2], prev_tip: Optional[Vec2], player_id: int) -> None:
        segments: List[Tuple[Vec2, Vec2]] = list(trail.segments())
        if prev_tip is not None and fingertip is not None:
            segments.append((prev_tip, fingertip))
        if not segments:
            return

        sliced_now = 0
        last_slice_angle = 0.0
        for fruit in self.fruits:
            if fruit.sliced:
                continue
            for p1, p2 in segments:
                dx, dy = p2[0] - p1[0], p2[1] - p1[1]
                if dx * dx + dy * dy < self._MIN_SLICE_DIST_SQ:
                    continue
                if segment_circle_intersect(p1, p2, (fruit.x, fruit.y), fruit.hitbox_radius()):
                    last_slice_angle = math.atan2(dy, dx)
                    
                    if fruit.kind.name in ("giant_watermelon", "giant_banana", "giant_apple") and fruit.hp > 1:
                        fruit.hp -= 1
                        self.particles.spawn_spark_splash((fruit.x, fruit.y), color=fruit.kind.color, count=15)
                        self.shake_screen(intensity=10.0, duration=0.15)
                        self.spawn_popup((fruit.x, fruit.y), "HIT!", (255, 80, 80), scale=1.2)
                        self.sounds.play("hit")
                        self.boss_hit_flash = 0.10
                        fruit.y = max(180.0, fruit.y - 3.0)
                    else:
                        self._on_slice(fruit, last_slice_angle, player_id)
                        sliced_now += 1
                    break  # next fruit
                    
        if sliced_now >= 2:
            self.combo_flash = (sliced_now, time.monotonic(), player_id)

    def _on_slice(self, fruit: Fruit, slice_angle: float, player_id: int) -> None:
        fruit.sliced = True
        
        p_color = (255, 60, 60) if player_id in (0, 1) else (60, 220, 255)
        self.shake_screen(intensity=6.0, duration=0.1)
        
        # Bomb collision
        if fruit.is_bomb or fruit.kind.name == "mega_bomb":
            is_mega = fruit.kind.name == "mega_bomb"
            penalty = -15 if is_mega else -5
            
            self.particles.spawn_splash((fruit.x, fruit.y), (255, 90, 20), count=50 if is_mega else 25)
            self.particles.spawn_spark_splash((fruit.x, fruit.y), color=(255, 230, 50), count=40 if is_mega else 20)
            
            self.shake_screen(intensity=26.0 if is_mega else 14.0, duration=0.45 if is_mega else 0.25)
            self.award_score(penalty, player_id)
            self.spawn_popup((fruit.x, fruit.y), f"{penalty} 감점!", (255, 50, 50), scale=1.4 if is_mega else 1.0)
            
            if is_mega:
                self.sounds.play("mega_bomb")
            else:
                self.sounds.play("bomb")
            
            if is_mega:
                for f in self.fruits:
                    if not f.sliced and f is not fruit:
                        f.sliced = True
                        if not f.is_bomb and f.kind.name != "mega_bomb":
                            self.halves.extend(make_halves(f, random.uniform(0, math.tau)))
                self.spawn_popup((self.screen_w // 2, self.screen_h // 2 - 50), "보드 클리어!", (255, 50, 50), scale=1.6)
                
            if self.game_mode == "versus":
                self.stuntimes[player_id] = time.monotonic() + (2.5 if is_mega else 1.5)
                
            self.halves.extend(make_halves(fruit, slice_angle, speed=260.0))
            return
            
        # Standard Fruit Slices
        self.halves.extend(make_halves(fruit, slice_angle))
        self.particles.spawn_splash((fruit.x, fruit.y), fruit.kind.juice, count=24)
        self.particles.spawn_spark_splash((fruit.x, fruit.y), color=p_color, count=12)
        
        points = 1
        if fruit.kind.name == "golden_apple":
            points = 10 if self.game_mode != "versus" else 5
            self.particles.spawn_gold_splash((fruit.x, fruit.y), count=30)
            self.spawn_popup((fruit.x, fruit.y), f"+{points} 황금!", (255, 215, 0), scale=1.4)
            self.sounds.play("special")
            
        elif fruit.kind.name == "ice_banana":
            points = 2
            self.freeze_timer = 5.0
            self.particles.spawn_ice_splash((fruit.x, fruit.y), count=25)
            self.spawn_popup((fruit.x, fruit.y), "시간 정지!", (100, 220, 255), scale=1.4)
            self.sounds.play("special")
            
        elif fruit.kind.name == "frenzy_orange":
            points = 2
            self.frenzy_timer = 5.0
            self.spawn_popup((fruit.x, fruit.y), "피버 타임!", (255, 125, 0), scale=1.4)
            self.sounds.play("special")
            
        elif fruit.kind.name in ("giant_watermelon", "giant_banana", "giant_apple"):
            points = 50 if self.game_mode != "versus" else 30
            self.particles.spawn_splash((fruit.x, fruit.y), fruit.kind.juice, count=60)
            self.particles.spawn_spark_splash((fruit.x, fruit.y), color=fruit.kind.color, count=40)
            boss_korean_name = "왕수박" if fruit.kind.name == "giant_watermelon" else ("왕바나나" if fruit.kind.name == "giant_banana" else "왕사과")
            self.spawn_popup((fruit.x, fruit.y), f"{boss_korean_name} 처치! +{points}", (60, 230, 60), scale=1.6)
            self.sounds.play("mega_bomb")
            self.shake_screen(25.0, 0.45)
            
        elif fruit.kind.name == "hourglass":
            points = 0
            if self.game_mode == "coop":
                self.game_timer = min(self.ROUND_DURATION, self.game_timer + 5.0)
                self.particles.spawn_gold_splash((fruit.x, fruit.y), count=20)
                self.spawn_popup((fruit.x, fruit.y), "+5초 연장!", (200, 100, 255), scale=1.4)
                self.sounds.play("special")
                
        else:
            now = time.monotonic()
            p_idx = 0 if player_id in (0, 1) else 1
            slice_times = self.slice_times_p[p_idx] if self.game_mode == "versus" else self.slice_times_shared
            slice_times = [t for t in slice_times if now - t <= self.COMBO_WINDOW]
            slice_times.append(now)
            
            if self.game_mode == "versus":
                self.slice_times_p[p_idx] = slice_times
            else:
                self.slice_times_shared = slice_times
                
            if len(slice_times) >= 3:
                points += 5
                self.combo_flash = (len(slice_times), now, p_idx)
                self.spawn_popup((fruit.x, fruit.y), f"콤보 x{len(slice_times)}! +5", (255, 220, 80), scale=1.3)
                self.sounds.play("combo")
            else:
                self.spawn_popup((fruit.x, fruit.y), f"+{points}", (255, 255, 255))
                self.sounds.play("slice")
                
        self.award_score(points, player_id)

    def update(self, dt: float, fingertips_norm: List[Optional[Vec2]]) -> None:
        fingertips_px: List[Optional[Vec2]] = [None for _ in range(NUM_HANDS)]
        now = time.monotonic()
        
        for i in range(min(NUM_HANDS, len(fingertips_norm))):
            fn = fingertips_norm[i]
            if fn is None:
                continue
            fingertips_px[i] = (fn[0] * self.screen_w, fn[1] * self.screen_h)
            
            if self.game_mode == "versus" and now < self.stuntimes[i]:
                self.trails[i].add(fingertips_px[i])
                continue
                
            self.trails[i].add(fingertips_px[i])
            
        for t in self.trails:
            t.prune()
            
        # Screen Shake Update
        if self.shake_timer > 0:
            self.shake_timer -= dt
            self.shake_offset_x = random.randint(-int(self.shake_intensity), int(self.shake_intensity))
            self.shake_offset_y = random.randint(-int(self.shake_intensity), int(self.shake_intensity))
            self.shake_intensity = max(0.0, self.shake_intensity - 40.0 * dt)
            if self.shake_timer <= 0:
                self.shake_intensity = 0.0
                self.shake_offset_x = 0
                self.shake_offset_y = 0
        else:
            self.shake_offset_x = 0
            self.shake_offset_y = 0
            
        if self.freeze_timer > 0:
            self.freeze_timer = max(0.0, self.freeze_timer - dt)
            self.sounds.play_bgm("slow")
        else:
            self.sounds.play_bgm("normal")
            
        if self.frenzy_timer > 0:
            self.frenzy_timer = max(0.0, self.frenzy_timer - dt)
            
        if self.boss_hit_flash > 0:
            self.boss_hit_flash = max(0.0, self.boss_hit_flash - dt)
            
        dt_physics = dt * 0.3 if self.freeze_timer > 0 else dt
        
        # Popups
        for p in self.popups:
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.life -= dt
        self.popups = [p for p in self.popups if p.life > 0]
        
        if self.state is GameState.COUNTDOWN:
            self.countdown_timer -= dt
            current_sec = math.ceil(self.countdown_timer)
            if current_sec > 0 and current_sec != self.countdown_last_seconds:
                self.sounds.play("tick")
                self.countdown_last_seconds = current_sec
                
            if self.countdown_timer <= 0.0:
                self.sounds.play("start")
                self.state = GameState.PLAYING
                self.game_timer = self.ROUND_DURATION
                self._next_spawn = time.monotonic() + 0.5
                self.spawn_popup((self.screen_w // 2, self.screen_h // 2), "START!", (50, 255, 50), scale=2.5)
                            
        elif self.state is GameState.GAME_OVER:
            for i in range(NUM_HANDS):
                if fingertips_px[i] is None:
                    continue
                segments = list(self.trails[i].segments())
                if self._prev_tips[i] is not None:
                    segments.append((self._prev_tips[i], fingertips_px[i]))
                if not segments:
                    continue
                
                for btn in self.game_over_buttons:
                    for p1, p2 in segments:
                        if segment_circle_intersect(p1, p2, (btn.x, btn.y), btn.r):
                            self.shake_screen(12.0, 0.25)
                            self.particles.spawn_spark_splash((btn.x, btn.y), color=btn.color, count=30)
                            self.particles.spawn_splash((btn.x, btn.y), btn.color, count=20)
                            self.sounds.play("click")
                            if btn.mode == "restart":
                                self.reset(self.game_mode)
                            elif btn.mode == "menu":
                                self.go_to_menu()
                            break
                            
        elif self.state is GameState.PLAYING:
            timer_dt = dt * 0.3 if self.freeze_timer > 0 else dt
            self.game_timer = max(0.0, self.game_timer - timer_dt)
            if self.game_timer <= 0.0:
                self.state = GameState.GAME_OVER
                if self.game_mode == "versus":
                    self.high_score = max(self.high_score, self.score_p1, self.score_p2)
                else:
                    self.high_score = max(self.high_score, self.score)
            else:
                self._maybe_spawn()
                for fruit in self.fruits:
                    fruit.update(dt_physics, self.GRAVITY)
                for i in range(NUM_HANDS):
                    if fingertips_px[i] is None:
                        continue
                    if self.game_mode == "versus" and now < self.stuntimes[i]:
                        continue
                    self._slice_fruits(self.trails[i], fingertips_px[i], self._prev_tips[i], player_id=i)
                    
                self.fruits = [
                    f for f in self.fruits
                    if not f.crossed_floor(self.screen_h)
                    and not f.offscreen(self.screen_h)
                    and not f.sliced
                ]
                
        for half in self.halves:
            half.update(dt_physics, self.GRAVITY)
        self.halves = [h for h in self.halves if not h.offscreen(self.screen_h)]
        self.particles.update(dt_physics)
        
        self._prev_tips = list(fingertips_px)

    def draw(self, surface: pygame.Surface, background: Optional[pygame.Surface]) -> None:
        if background is not None:
            self.game_surface.blit(background, (0, 0))
            overlay = pygame.Surface(self.game_surface.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 110))
            self.game_surface.blit(overlay, (0, 0))
        else:
            self.game_surface.fill((10, 10, 20))
            
        if self.state is GameState.COUNTDOWN:
            self._draw_countdown(self.game_surface)
            for i in range(NUM_HANDS):
                color = self._get_trail_color(i)
                self.trails[i].draw(self.game_surface, color)
        elif self.state is GameState.START_MENU:
            self._draw_start_menu(self.game_surface)
        else:
            for fruit in self.fruits:
                fruit.draw(self.game_surface)
            for half in self.halves:
                half.draw(self.game_surface)
            self.particles.draw(self.game_surface)
            
            for i in range(NUM_HANDS):
                color = self._get_trail_color(i)
                self.trails[i].draw(self.game_surface, color)
                
            self._draw_hud(self.game_surface)
            
            if self.state is GameState.GAME_OVER:
                self._draw_game_over(self.game_surface)
                
        self._draw_popups(self.game_surface)
        self._draw_finger_labels(self.game_surface)
        
        # Color overlay filters
        if self.freeze_timer > 0:
            freeze_overlay = pygame.Surface(self.game_surface.get_size(), pygame.SRCALPHA)
            freeze_overlay.fill((0, 140, 255, 50))
            self.game_surface.blit(freeze_overlay, (0, 0))
            
        if self.frenzy_timer > 0:
            frenzy_overlay = pygame.Surface(self.game_surface.get_size(), pygame.SRCALPHA)
            frenzy_overlay.fill((255, 100, 0, 40))
            self.game_surface.blit(frenzy_overlay, (0, 0))
            
        if self.boss_hit_flash > 0:
            flash_overlay = pygame.Surface(self.game_surface.get_size(), pygame.SRCALPHA)
            alpha = int(self.boss_hit_flash / 0.10 * 100)
            flash_overlay.fill((255, 255, 255, alpha))
            self.game_surface.blit(flash_overlay, (0, 0))
            
        # Draw game_surface onto main screen with shake offset
        surface.fill((0, 0, 0))
        surface.blit(self.game_surface, (self.shake_offset_x, self.shake_offset_y))

    def _draw_finger_labels(self, surface: pygame.Surface) -> None:
        now = time.monotonic()
        for i in range(NUM_HANDS):
            tip = self._prev_tips[i]
            if tip is None:
                continue
                
            is_stunned = (self.game_mode == "versus" and now < self.stuntimes[i])
            color = self._get_trail_color(i)
            
            pygame.draw.circle(surface, (255, 255, 255), (int(tip[0]), int(tip[1])), 8)
            pygame.draw.circle(surface, color, (int(tip[0]), int(tip[1])), 10, width=2)
            
            label = "P1" if i in (0, 1) else "P2"
            lbl_color = (255, 255, 255) if not is_stunned else (150, 150, 150)
            lbl_text = self._font_tiny.render(label, True, lbl_color)
            surface.blit(lbl_text, (int(tip[0]) + 14, int(tip[1]) - 10))
            
            if is_stunned:
                stun_text = self._font_tiny.render("기절!", True, (255, 80, 80))
                surface.blit(stun_text, (int(tip[0]) - 14, int(tip[1]) - 28))

    def _draw_popups(self, surface: pygame.Surface) -> None:
        for p in self.popups:
            alpha = max(0.0, min(1.0, p.life / p.max_life))
            font = pygame.font.SysFont("malgungothic,applesdgothicneo,nanumgothic,nanumbarungothic,arial", p.size, bold=p.is_bold)
            rendered = font.render(p.text, True, p.color)
            rendered.set_alpha(int(alpha * 255))
            rect = rendered.get_rect(center=(int(p.x), int(p.y)))
            surface.blit(rendered, rect)

    def _draw_start_menu(self, surface: pygame.Surface) -> None:
        title_text = self._font_huge.render("프루트 닌자: 파티 에디션", True, (255, 215, 0))
        title_rect = title_text.get_rect(center=(self.screen_w // 2, 120))
        
        shadow_text = self._font_huge.render("프루트 닌자: 파티 에디션", True, (100, 80, 0))
        shadow_rect = shadow_text.get_rect(center=(self.screen_w // 2 + 3, 123))
        
        surface.blit(shadow_text, shadow_rect)
        surface.blit(title_text, title_rect)
        
        inst_text = self._font_small.render("원하는 모드를 검지 손가락으로 베어서 시작하세요!", True, (230, 230, 230))
        inst_rect = inst_text.get_rect(center=(self.screen_w // 2, 200))
        surface.blit(inst_text, inst_rect)
        
        for btn in self.menu_buttons:
            pygame.draw.circle(surface, btn.color, (btn.x, btn.y), btn.r, width=4)
            pygame.draw.circle(surface, (255, 255, 255), (btn.x, btn.y), btn.r - 4, width=1)
            
            fill_surf = pygame.Surface((btn.r*2, btn.r*2), pygame.SRCALPHA)
            pygame.draw.circle(fill_surf, (*btn.color, 40), (btn.r, btn.r), btn.r)
            surface.blit(fill_surf, (btn.x - btn.r, btn.y - btn.r))
            
            txt = self._font.render(btn.text, True, (255, 255, 255))
            txt_rect = txt.get_rect(center=(btn.x, btn.y - 12))
            surface.blit(txt, txt_rect)
            
            sub = self._font_small.render(btn.subtext, True, (220, 220, 220))
            sub_rect = sub.get_rect(center=(btn.x, btn.y + 24))
            surface.blit(sub, sub_rect)

    def _draw_hud(self, surface: pygame.Surface) -> None:
        if self.game_mode == "versus":
            score_p1_text = self._font.render(f"P1 점수: {self.score_p1}", True, (255, 100, 100))
            surface.blit(score_p1_text, (28, 20))
            
            score_p2_text = self._font.render(f"P2 점수: {self.score_p2}", True, (100, 200, 255))
            rect_p2 = score_p2_text.get_rect(topright=(self.screen_w - 28, 20))
            surface.blit(score_p2_text, rect_p2)
        else:
            score_prefix = "협동 점수" if self.game_mode == "coop" else "점수"
            score_text = self._font.render(f"{score_prefix}: {self.score}", True, (255, 255, 255))
            surface.blit(score_text, (28, 20))
            
        t = self.game_timer
        ratio = t / self.ROUND_DURATION
        if ratio > 0.5:
            color = (255, 255, 255)
        elif ratio > 0.2:
            color = (255, 220, 80)
        else:
            color = (255, 90, 90)
            
        timer_text = self._font.render(f"{t:0.1f}초", True, color)
        
        if self.game_mode == "versus":
            timer_rect = timer_text.get_rect(center=(self.screen_w // 2, 38))
            surface.blit(timer_text, timer_rect)
            
            bar_w = 200
            bar_h = 8
            bar_x = self.screen_w // 2 - bar_w // 2
            bar_y = 66
            pygame.draw.rect(surface, (60, 60, 60), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
            fill_w = int(bar_w * max(0.0, min(1.0, ratio)))
            if fill_w > 0:
                pygame.draw.rect(surface, color, (bar_x, bar_y, fill_w, bar_h), border_radius=4)
        else:
            timer_rect = timer_text.get_rect(topright=(self.screen_w - 28, 20))
            surface.blit(timer_text, timer_rect)
            
            bar_w = 280
            bar_h = 12
            bar_x = self.screen_w - 28 - bar_w
            bar_y = 70
            pygame.draw.rect(surface, (60, 60, 60), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
            fill_w = int(bar_w * max(0.0, min(1.0, ratio)))
            if fill_w > 0:
                pygame.draw.rect(surface, color, (bar_x, bar_y, fill_w, bar_h), border_radius=4)
                
        n, t_combo, pid = self.combo_flash
        if n >= 3:
            age = time.monotonic() - t_combo
            if age < 1.2:
                alpha = max(0.0, 1.0 - age / 1.2)
                p_text = f"P{pid+1} " if self.game_mode == "versus" else ""
                txt_color = (255, 100, 100) if pid == 0 and self.game_mode == "versus" else ((100, 200, 255) if pid == 1 and self.game_mode == "versus" else (255, 220, 80))
                text = self._font_big.render(f"{p_text}콤보 x{n}!", True, txt_color)
                text.set_alpha(int(alpha * 255))
                center = (self.screen_w // 2, 120)
                surface.blit(text, text.get_rect(center=center))

    def _draw_game_over(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        surface.blit(overlay, (0, 0))
        
        title = self._font_big.render("시간 종료!", True, (255, 220, 80))
        surface.blit(title, title.get_rect(center=(self.screen_w // 2, self.screen_h // 2 - 180)))
        
        if self.game_mode == "versus":
            p1_s, p2_s = self.score_p1, self.score_p2
            if p1_s > p2_s:
                w_text = "플레이어 1 승리!"
                w_color = (255, 100, 100)
            elif p2_s > p1_s:
                w_text = "플레이어 2 승리!"
                w_color = (100, 200, 255)
            else:
                w_text = "무승부!"
                w_color = (220, 220, 220)
                
            win_txt = self._font_big.render(w_text, True, w_color)
            surface.blit(win_txt, win_txt.get_rect(center=(self.screen_w // 2, self.screen_h // 2 - 90)))
            
            score_txt = self._font.render(f"P1: {p1_s}점  vs  P2: {p2_s}점", True, (255, 255, 255))
            surface.blit(score_txt, score_txt.get_rect(center=(self.screen_w // 2, self.screen_h // 2 - 10)))
        else:
            score_txt = self._font.render(f"최종 점수: {self.score}", True, (255, 255, 255))
            surface.blit(score_txt, score_txt.get_rect(center=(self.screen_w // 2, self.screen_h // 2 - 60)))
            
            if self.high_score:
                hs = self._font_small.render(f"최고 점수: {self.high_score}", True, (220, 220, 220))
                surface.blit(hs, hs.get_rect(center=(self.screen_w // 2, self.screen_h // 2 - 10)))
                
        for btn in self.game_over_buttons:
            pygame.draw.circle(surface, btn.color, (btn.x, btn.y), btn.r, width=4)
            pygame.draw.circle(surface, (255, 255, 255), (btn.x, btn.y), btn.r - 4, width=1)
            
            fill_surf = pygame.Surface((btn.r*2, btn.r*2), pygame.SRCALPHA)
            pygame.draw.circle(fill_surf, (*btn.color, 40), (btn.r, btn.r), btn.r)
            surface.blit(fill_surf, (btn.x - btn.r, btn.y - btn.r))
            
            txt = self._font.render(btn.text, True, (255, 255, 255))
            txt_rect = txt.get_rect(center=(btn.x, btn.y - 10))
            surface.blit(txt, txt_rect)
            
            sub = self._font_tiny.render(btn.subtext, True, (200, 200, 200))
            sub_rect = sub.get_rect(center=(btn.x, btn.y + 24))
            surface.blit(sub, sub_rect)
            
        prompt = self._font_tiny.render("키보드 조작: R 키 (협동 모드 재시작)  /  ESC 키 (게임 종료)", True, (160, 160, 160))
        surface.blit(prompt, prompt.get_rect(center=(self.screen_w // 2, self.screen_h // 2 + 190)))

    def _get_trail_color(self, idx: int) -> Tuple[int, int, int]:
        colors = [
            (255, 60, 60),   # P1 - 오른손 (빨강)
            (255, 140, 60),  # P1 - 왼손 (주황)
            (60, 220, 255),  # P2 - 오른손 (하늘)
            (60, 255, 220)   # P2 - 왼손 (청록)
        ]
        return colors[idx % len(colors)]

    def _draw_countdown(self, surface: pygame.Surface) -> None:
        val = math.ceil(self.countdown_timer)
        if val > 0:
            txt = str(val)
            color = (255, 220, 80)
            frac = self.countdown_timer - int(self.countdown_timer)
            scale = 1.0 + frac * 0.5
            size = int(120 * scale)
            
            font = pygame.font.SysFont("malgungothic,applesdgothicneo,nanumgothic,nanumbarungothic,arial", size, bold=True)
            rendered = font.render(txt, True, color)
            rect = rendered.get_rect(center=(self.screen_w // 2, self.screen_h // 2))
            
            # 뒷배경 원
            circle_size = int(200 * scale)
            circle_surf = pygame.Surface((circle_size, circle_size), pygame.SRCALPHA)
            pygame.draw.circle(circle_surf, (0, 0, 0, 120), (circle_size // 2, circle_size // 2), int(90 * scale))
            surface.blit(circle_surf, (self.screen_w // 2 - circle_size // 2, self.screen_h // 2 - circle_size // 2))
            
            surface.blit(rendered, rect)
            
            info_text = self._font.render("2인 협동 모드 시작 준비...", True, (255, 255, 255))
            info_rect = info_text.get_rect(center=(self.screen_w // 2, self.screen_h // 2 - 150))
            surface.blit(info_text, info_rect)

