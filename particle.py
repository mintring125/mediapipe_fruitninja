"""Splash particle system used for slice juice effects."""
from __future__ import annotations

import math
import random
from typing import List, Tuple

import pygame

from utils import Vec2

Color = Tuple[int, int, int]


class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "radius", "style")

    def __init__(self, x: float, y: float, vx: float, vy: float, color: Color, life: float, radius: float, style: str = "juice") -> None:
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life
        self.radius = radius
        self.style = style

    def update(self, dt: float, gravity: float) -> None:
        self.vy += gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    def alive(self) -> bool:
        return self.life > 0


class ParticleSystem:
    def __init__(self, gravity: float = 900.0) -> None:
        self.gravity = gravity
        self.particles: List[Particle] = []

    def spawn_splash(self, pos: Vec2, color: Color, count: int = 24) -> None:
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(120, 420)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - random.uniform(0, 200)
            life = random.uniform(0.4, 0.9)
            radius = random.uniform(2.5, 6.0)
            self.particles.append(Particle(pos[0], pos[1], vx, vy, color, life, radius, "juice"))

    def spawn_spark_splash(self, pos: Vec2, color: Color = (255, 220, 80), count: int = 15) -> None:
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(180, 500)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - random.uniform(0, 100)
            life = random.uniform(0.2, 0.5)  # sparks fade fast
            radius = random.uniform(2.0, 4.0)
            self.particles.append(Particle(pos[0], pos[1], vx, vy, color, life, radius, "spark"))

    def spawn_gold_splash(self, pos: Vec2, count: int = 20) -> None:
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(100, 350)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - random.uniform(50, 150)
            life = random.uniform(0.5, 1.0)
            radius = random.uniform(3.0, 6.0)
            self.particles.append(Particle(pos[0], pos[1], vx, vy, (255, 215, 0), life, radius, "gold"))

    def spawn_ice_splash(self, pos: Vec2, count: int = 20) -> None:
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(80, 300)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - random.uniform(0, 100)
            life = random.uniform(0.4, 0.8)
            radius = random.uniform(3.0, 6.5)
            self.particles.append(Particle(pos[0], pos[1], vx, vy, (180, 240, 255), life, radius, "ice"))

    def update(self, dt: float) -> None:
        for p in self.particles:
            p.update(dt, self.gravity)
        self.particles = [p for p in self.particles if p.alive()]

    def draw(self, surface: pygame.Surface) -> None:
        for p in self.particles:
            a = max(0.0, min(1.0, p.life / p.max_life))
            
            if p.style == "juice":
                r = max(1, int(p.radius * (0.5 + 0.5 * a)))
                c = (
                    int(p.color[0] * a + 255 * (1 - a) * 0.3),
                    int(p.color[1] * a + 255 * (1 - a) * 0.3),
                    int(p.color[2] * a + 255 * (1 - a) * 0.3),
                )
                c = tuple(max(0, min(255, v)) for v in c)
                pygame.draw.circle(surface, c, (int(p.x), int(p.y)), r)
                
            elif p.style == "spark":
                # Draw a line along the velocity vector
                length_factor = 0.08 * a
                p2_x = p.x + p.vx * length_factor
                p2_y = p.y + p.vy * length_factor
                pygame.draw.line(surface, p.color, (int(p.x), int(p.y)), (int(p2_x), int(p2_y)), max(1, int(p.radius * 0.5)))
                
            elif p.style in ("gold", "ice"):
                r = max(1, int(p.radius * (0.4 + 0.6 * a)))
                points = [
                    (p.x, p.y - r),
                    (p.x + r, p.y),
                    (p.x, p.y + r),
                    (p.x - r, p.y)
                ]
                pygame.draw.polygon(surface, p.color, points)

