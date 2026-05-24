"""Fruit and bomb entities with physics and procedural rendering."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Tuple, Optional

import pygame

Color = Tuple[int, int, int]


@dataclass
class FruitKind:
    name: str
    color: Color
    juice: Color
    radius: int
    has_leaf: bool = True
    highlight: Color = (255, 255, 255)


FRUIT_KINDS = [
    # Scaled up ~1.5x
    FruitKind("apple", (220, 50, 50), (220, 50, 60), 62, True, (255, 200, 200)),
    FruitKind("orange", (240, 140, 30), (255, 170, 60), 64, True, (255, 220, 160)),
    FruitKind("watermelon", (40, 160, 70), (230, 70, 90), 80, True, (180, 230, 180)),
    FruitKind("lemon", (240, 220, 60), (255, 240, 120), 55, True, (255, 255, 200)),
    FruitKind("pineapple", (230, 200, 50), (255, 240, 130), 72, True, (255, 235, 150)),
]
BOMB_KIND = FruitKind("bomb", (30, 30, 30), (255, 90, 20), 58, False, (140, 140, 140))

# Special Kinds
GOLDEN_APPLE_KIND = FruitKind("golden_apple", (255, 215, 0), (255, 220, 100), 75, True, (255, 255, 255))
ICE_BANANA_KIND = FruitKind("ice_banana", (80, 190, 240), (160, 240, 255), 70, False, (220, 255, 255))
FRENZY_ORANGE_KIND = FruitKind("frenzy_orange", (255, 70, 0), (255, 140, 0), 72, True, (255, 210, 100))
GIANT_WATERMELON_KIND = FruitKind("giant_watermelon", (40, 160, 70), (230, 70, 90), 130, True, (180, 230, 180))
GIANT_BANANA_KIND = FruitKind("giant_banana", (255, 210, 0), (255, 230, 100), 120, False, (255, 255, 255))
GIANT_APPLE_KIND = FruitKind("giant_apple", (230, 30, 30), (240, 60, 80), 120, True, (255, 200, 200))
HOURGLASS_KIND = FruitKind("hourglass", (180, 110, 230), (200, 150, 255), 68, False, (230, 210, 255))
MEGA_BOMB_KIND = FruitKind("mega_bomb", (180, 20, 20), (255, 50, 50), 75, False, (255, 150, 150))

_HP_FONT: Optional[pygame.font.Font] = None

def _get_hp_font() -> pygame.font.Font:
    global _HP_FONT
    if _HP_FONT is None:
        if not pygame.font.get_init():
            pygame.font.init()
        kor_font = "malgungothic,applesdgothicneo,nanumgothic,nanumbarungothic,arial"
        _HP_FONT = pygame.font.SysFont(kor_font, 14, bold=True)
    return _HP_FONT


# Body-surface cache: each kind has one rendered body that is reused as the
# basis for both whole-fruit rendering and post-slice halves.
_BODY_CACHE: "dict[str, pygame.Surface]" = {}


def _build_body(kind: FruitKind) -> pygame.Surface:
    r = kind.radius
    d = r * 2 + 20
    surf = pygame.Surface((d, d), pygame.SRCALPHA)
    cx, cy = d // 2, d // 2
    if kind is BOMB_KIND:
        pygame.draw.circle(surf, (20, 20, 20), (cx, cy), r)
        pygame.draw.circle(surf, (60, 60, 60), (cx - r // 3, cy - r // 3), r // 3)
        pygame.draw.line(surf, (120, 80, 40), (cx + int(r * 0.7), cy - int(r * 0.7)),
                         (cx + r, cy - r - 6), 4)
        pygame.draw.circle(surf, (255, 200, 40), (cx + r, cy - r - 6), 5)
        pygame.draw.circle(surf, (255, 120, 0), (cx + r, cy - r - 6), 3)
    elif kind.name == "mega_bomb":
        pygame.draw.circle(surf, (180, 20, 20), (cx, cy), r)
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            sp_x = cx + int(math.cos(rad) * (r + 8))
            sp_y = cy + int(math.sin(rad) * (r + 8))
            pygame.draw.line(surf, (180, 20, 20), (cx, cy), (sp_x, sp_y), 6)
        pygame.draw.circle(surf, (30, 30, 30), (cx, cy), r - 10)
        pygame.draw.circle(surf, (255, 200, 0), (cx, cy), 15)
        pygame.draw.line(surf, (120, 80, 40), (cx + int(r * 0.7), cy - int(r * 0.7)),
                         (cx + r, cy - r - 6), 4)
        pygame.draw.circle(surf, (255, 80, 0), (cx + r, cy - r - 6), 7)
    elif kind.name == "golden_apple":
        pygame.draw.circle(surf, kind.color, (cx, cy), r)
        shade = (180, 140, 10)
        pygame.draw.circle(surf, shade, (cx + int(r * 0.25), cy + int(r * 0.25)), int(r * 0.85))
        pygame.draw.circle(surf, kind.color, (cx, cy), r)
        pygame.draw.circle(surf, kind.highlight,
                           (cx - int(r * 0.35), cy - int(r * 0.35)),
                           max(3, int(r * 0.25)))
        pygame.draw.ellipse(surf, (255, 230, 100), (cx - 6, cy - r - 8, 18, 12))
    elif kind.name == "ice_banana":
        pygame.draw.ellipse(surf, kind.color, (cx - r, cy - r // 2, r * 2, r))
        pygame.draw.ellipse(surf, (200, 240, 255), (cx - r + 15, cy - r // 3, r * 1.5, r // 3))
        pygame.draw.polygon(surf, (255, 255, 255), [(cx, cy - r//2), (cx + 10, cy), (cx, cy + r//2), (cx - 10, cy)])
    elif kind.name == "frenzy_orange":
        pygame.draw.circle(surf, kind.color, (cx, cy), r)
        pygame.draw.circle(surf, (255, 140, 0), (cx + int(r * 0.2), cy + int(r * 0.2)), int(r * 0.8))
        pygame.draw.circle(surf, kind.color, (cx, cy), r)
        pygame.draw.circle(surf, kind.highlight, (cx - int(r * 0.35), cy - int(r * 0.35)), max(3, int(r * 0.25)))
        pygame.draw.ellipse(surf, (255, 230, 50), (cx - r + 10, cy - 8, r*2 - 20, 16), 3)
    elif kind.name == "giant_banana":
        pygame.draw.ellipse(surf, kind.color, (cx - r, cy - r // 2, r * 2, r))
        pygame.draw.ellipse(surf, (255, 240, 150), (cx - r + 20, cy - r // 3, r * 1.6, r // 3.5))
        pygame.draw.circle(surf, (100, 70, 30), (cx - r + 12, cy), 12)
        pygame.draw.circle(surf, (100, 70, 30), (cx + r - 12, cy), 8)
    elif kind.name == "giant_apple":
        r_sub = int(r * 0.9)
        pygame.draw.circle(surf, kind.color, (cx - int(r * 0.18), cy), r_sub)
        pygame.draw.circle(surf, kind.color, (cx + int(r * 0.18), cy), r_sub)
        pygame.draw.circle(surf, kind.highlight, (cx - int(r * 0.35), cy - int(r * 0.35)), int(r * 0.25))
        pygame.draw.circle(surf, (150, 10, 10), (cx, cy + int(r * 0.75)), int(r * 0.2))
        pygame.draw.line(surf, (110, 70, 30), (cx, cy - r_sub + 10), (cx + 10, cy - r_sub - 15), 6)
    elif kind.name == "hourglass":
        pygame.draw.polygon(surf, (200, 180, 240), [
            (cx - 25, cy - 35), (cx + 25, cy - 35),
            (cx + 6, cy), (cx - 6, cy)
        ])
        pygame.draw.polygon(surf, (200, 180, 240), [
            (cx - 6, cy), (cx + 6, cy),
            (cx + 25, cy + 35), (cx - 25, cy + 35)
        ])
        pygame.draw.polygon(surf, (255, 255, 150), [
            (cx - 12, cy + 18), (cx + 12, cy + 18),
            (cx + 22, cy + 33), (cx - 22, cy + 33)
        ])
    else:
        pygame.draw.circle(surf, kind.color, (cx, cy), r)
        shade = tuple(max(0, int(c * 0.65)) for c in kind.color)
        pygame.draw.circle(surf, shade, (cx + int(r * 0.25), cy + int(r * 0.25)),
                           int(r * 0.85))
        pygame.draw.circle(surf, kind.color, (cx, cy), r)
        pygame.draw.circle(surf, kind.highlight,
                           (cx - int(r * 0.35), cy - int(r * 0.35)),
                           max(3, int(r * 0.25)))
        if kind.name in ("watermelon", "giant_watermelon"):
            pygame.draw.circle(surf, (40, 160, 70), (cx, cy), r, width=8)
            pygame.draw.circle(surf, (220, 230, 220), (cx, cy), r - 6, width=3)
            pygame.draw.circle(surf, (230, 70, 90), (cx, cy), r - 10)
            n_seeds = 12 if kind.name == "giant_watermelon" else 6
            for i in range(n_seeds):
                ang = i * (math.tau / n_seeds)
                sx = cx + int(math.cos(ang) * (r - 22))
                sy = cy + int(math.sin(ang) * (r - 22))
                pygame.draw.ellipse(surf, (40, 30, 20), (sx - 3, sy - 5, 6, 10))
        if kind.has_leaf:
            pygame.draw.ellipse(surf, (60, 160, 70),
                                (cx - 6, cy - r - 8, 18, 12))
    return surf


def _body_surface(kind: FruitKind) -> pygame.Surface:
    cached = _BODY_CACHE.get(kind.name)
    if cached is not None:
        return cached
    surf = _build_body(kind)
    _BODY_CACHE[kind.name] = surf
    return surf


class Fruit:
    """A whole fruit (or bomb) with ballistic physics, slicable hitbox."""

    def __init__(self, x: float, y: float, vx: float, vy: float, kind: FruitKind) -> None:
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.kind = kind
        self.radius = kind.radius
        self.rot = random.uniform(0, math.tau)
        self.rot_speed = random.uniform(-2.0, 2.0)
        self.sliced = False
        self.hp = 100 if kind.name in ("giant_watermelon", "giant_banana", "giant_apple") else 1
        self.hover_time = 0.0

    @property
    def is_bomb(self) -> bool:
        return self.kind is BOMB_KIND

    def update(self, dt: float, gravity: float) -> None:
        if self.kind.name in ("giant_watermelon", "giant_banana", "giant_apple"):
            target_x, target_y = 640.0, 280.0
            dx = target_x - self.x
            dy = target_y - self.y
            dist = math.hypot(dx, dy)
            if dist > 5.0:
                speed = 450.0
                self.x += (dx / dist) * speed * dt
                self.y += (dy / dist) * speed * dt
                self.rot += self.rot_speed * dt
            else:
                self.x = target_x
                self.hover_time += dt
                self.y = target_y + math.sin(self.hover_time * 5.0) * 15.0
                self.rot += 0.8 * dt
        else:
            self.vy += gravity * dt
            self.x += self.vx * dt
            self.y += self.vy * dt
            self.rot += self.rot_speed * dt

    def offscreen(self, screen_h: int) -> bool:
        return self.y - self.radius > screen_h + 60

    def crossed_floor(self, screen_h: int) -> bool:
        return (not self.sliced) and self.y - self.radius > screen_h + 30

    def hitbox_radius(self) -> float:
        return self.radius * 1.15

    def draw(self, surface: pygame.Surface) -> None:
        body = _body_surface(self.kind)
        rotated = pygame.transform.rotate(body, math.degrees(self.rot))
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated, rect)
        
        # Boss HP bar
        if self.kind.name in ("giant_watermelon", "giant_banana", "giant_apple") and self.hp > 0 and not self.sliced:
            bar_w = 160
            bar_h = 18
            bx = int(self.x - bar_w / 2)
            by = int(self.y - self.radius - 30)
            pygame.draw.rect(surface, (50, 10, 10), (bx, by, bar_w, bar_h), border_radius=4)
            fill_w = int(bar_w * max(0.0, min(1.0, self.hp / 100.0)))
            if fill_w > 0:
                pygame.draw.rect(surface, (230, 40, 40), (bx, by, fill_w, bar_h), border_radius=4)
            pygame.draw.rect(surface, (220, 220, 220), (bx, by, bar_w, bar_h), width=2, border_radius=4)
            
            font = _get_hp_font()
            text_str = f"{self.hp} / 100"
            text_surf = font.render(text_str, True, (255, 255, 255))
            text_rect = text_surf.get_rect(center=(bx + bar_w // 2, by + bar_h // 2))
            surface.blit(text_surf, text_rect)


class FruitHalf:
    """A half-fruit shrapnel that flies apart along the slice perpendicular."""

    LIFETIME = 1.4

    def __init__(self, x: float, y: float, vx: float, vy: float,
                 half_surf: pygame.Surface, rot_speed: float) -> None:
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self._surf = half_surf
        self.rot = 0.0
        self.rot_speed = rot_speed
        self.life = self.LIFETIME

    def update(self, dt: float, gravity: float) -> None:
        self.vy += gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rot += self.rot_speed * dt
        self.life -= dt

    def alive(self) -> bool:
        return self.life > 0

    def offscreen(self, screen_h: int) -> bool:
        return self.life <= 0 or self.y - 80 > screen_h + 100

    def draw(self, surface: pygame.Surface) -> None:
        if self.life <= 0:
            return
        rotated = pygame.transform.rotate(self._surf, math.degrees(self.rot))
        alpha = max(0.0, min(1.0, self.life / self.LIFETIME))
        rotated.set_alpha(int(alpha * 255))
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated, rect)


def _mask_half(body: pygame.Surface, slice_angle_rad: float, side: int) -> pygame.Surface:
    deg = math.degrees(slice_angle_rad)
    rotated = pygame.transform.rotate(body, -deg)
    w, h = rotated.get_size()
    half = pygame.Surface((w, h), pygame.SRCALPHA)
    mid = h // 2
    if side > 0:
        half.blit(rotated, (0, 0), area=pygame.Rect(0, 0, w, mid))
        pygame.draw.line(half, (40, 20, 10), (0, mid - 1), (w, mid - 1), 3)
    else:
        half.blit(rotated, (0, mid), area=pygame.Rect(0, mid, w, h - mid))
        pygame.draw.line(half, (40, 20, 10), (0, mid), (w, mid), 3)
    return pygame.transform.rotate(half, deg)


def make_halves(fruit: Fruit, slice_angle_rad: float, speed: float = 220.0) -> "list[FruitHalf]":
    body = _body_surface(fruit.kind)
    
    if fruit.kind.name in ("giant_watermelon", "giant_banana", "giant_apple"):
        halves = []
        # We generate 3 cut planes (slice_angle_rad, slice_angle_rad + 0.6, slice_angle_rad - 0.6)
        # Each plane cuts the fruit into an upper and lower half, creating 6 halves in total
        for i, angle_offset in enumerate([0.0, 0.6, -0.6]):
            ang = slice_angle_rad + angle_offset
            upper_surf = _mask_half(body, ang, +1)
            lower_surf = _mask_half(body, ang, -1)
            
            perp_x = -math.sin(ang)
            perp_y = math.cos(ang)
            
            # Spread out speeds and directions
            spd_u = speed * random.uniform(0.8, 1.4)
            spd_l = speed * random.uniform(0.8, 1.4)
            
            base_vx, base_vy = fruit.vx * 0.4, fruit.vy * 0.4
            
            halves.append(
                FruitHalf(fruit.x, fruit.y, base_vx + perp_x * spd_u, base_vy + perp_y * spd_u,
                          upper_surf, rot_speed=random.uniform(2.0, 5.0) * (1 if i%2==0 else -1))
            )
            halves.append(
                FruitHalf(fruit.x, fruit.y, base_vx - perp_x * spd_l, base_vy - perp_y * spd_l,
                          lower_surf, rot_speed=random.uniform(-5.0, -2.0) * (1 if i%2==0 else -1))
            )
        return halves
        
    upper_surf = _mask_half(body, slice_angle_rad, +1)
    lower_surf = _mask_half(body, slice_angle_rad, -1)

    perp_x = -math.sin(slice_angle_rad)
    perp_y = math.cos(slice_angle_rad)

    base_vx, base_vy = fruit.vx * 0.6, fruit.vy * 0.6
    halves = [
        FruitHalf(
            fruit.x, fruit.y,
            base_vx + perp_x * speed, base_vy + perp_y * speed,
            upper_surf, rot_speed=random.uniform(2.0, 5.0),
        ),
        FruitHalf(
            fruit.x, fruit.y,
            base_vx - perp_x * speed, base_vy - perp_y * speed,
            lower_surf, rot_speed=random.uniform(-5.0, -2.0),
        ),
    ]
    return halves


def make_fruit(spawn_x: float, screen_h: int, allow_bomb: bool, screen_w: int, specific_kind: Optional[FruitKind] = None) -> Fruit:
    if specific_kind is not None:
        kind = specific_kind
    else:
        if allow_bomb and random.random() < 0.18:
            kind = MEGA_BOMB_KIND if random.random() < 0.3 else BOMB_KIND
        else:
            if random.random() < 0.18:
                special_pool = [
                    GOLDEN_APPLE_KIND, ICE_BANANA_KIND, FRENZY_ORANGE_KIND,
                    GIANT_WATERMELON_KIND, GIANT_BANANA_KIND, GIANT_APPLE_KIND
                ]
                kind = random.choice(special_pool)
            else:
                kind = random.choice(FRUIT_KINDS)
                
    x = spawn_x
    y = screen_h + 60
    target_x = random.uniform(screen_w * 0.15, screen_w * 0.85)
    target_y = random.uniform(60, screen_h * 0.35)
    flight_time = random.uniform(1.2, 1.6)
    gravity = 1200.0
    vx = (target_x - x) / flight_time
    vy = (target_y - y - 0.5 * gravity * flight_time * flight_time) / flight_time
    return Fruit(x, y, vx, vy, kind)
