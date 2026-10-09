"""Reset celebrations for one ring: a popcorn burst (session) and confetti (weekly).

Everything here is pure: positions are in logical pixels relative to the ring's centre,
and randomness comes from an injected random.Random so frames are reproducible.
"""

from dataclasses import dataclass
import math

from PIL import Image, ImageDraw

from . import render


RING_RADIUS = 17
SWELL_MS = 170
SWELL_SCALE = 1.3
REAPPEAR_MS = 420
COUNT_MS = 600
SUPERSAMPLE = 2
CONFETTI_COLORS = ("#F0997B", "#5DCAA5", "#EF9F27", "#7F77DD", "#378ADD", "#FFFFFF")
# (time fraction, scale) for the ring coming back after the burst.
REAPPEAR_KEYS = ((0.0, 0.0), (0.6, 1.15), (0.8, 0.95), (1.0, 1.0))
KINDS = {
    "popcorn": {"count": 18, "speed": (90, 200), "lift": 60, "gravity": 380, "size": (2.0, 4.2),
                "life": (750, 1000), "gap": 180, "rect": False},
    "confetti": {"count": 46, "speed": (140, 300), "lift": 120, "gravity": 420, "size": (3.0, 5.0),
                 "life": (1300, 1550), "gap": 260, "rect": True},
}


@dataclass(frozen=True)
class Spark:
    x0: float
    y0: float
    vx: float
    vy: float
    gravity: float
    size: float
    color: str
    life: float
    rect: bool
    angle: float
    spin: float


@dataclass(frozen=True)
class Particle:
    x: float
    y: float
    size: float
    color: str
    alpha: float
    angle: float
    rect: bool


@dataclass(frozen=True)
class Effect:
    kind: str
    key: str
    value: float | None
    sparks: tuple
    duration: float
    previous: float | None = None


def create(kind, key, value, rng, previous=None):
    """Build an effect for the ring of `key`: it swells showing `previous`, bursts and
    comes back counting up to `value` (the new percent)."""
    if kind not in KINDS:
        raise ValueError("Tipo de animación no válido.")
    spec = KINDS[kind]
    if kind == "popcorn":
        palette = (render.COLORS[key], render.COLORS[key], render.GLASS_ACCENT_ON_LIGHT[key], "#FFFFFF")
    else:
        palette = CONFETTI_COLORS
    sparks = []
    for index in range(spec["count"]):
        angle = rng.random() * math.tau
        speed = spec["speed"][0] + rng.random() * (spec["speed"][1] - spec["speed"][0])
        sparks.append(Spark(
            x0=math.cos(angle) * RING_RADIUS, y0=math.sin(angle) * RING_RADIUS,
            vx=math.cos(angle) * speed, vy=math.sin(angle) * speed - spec["lift"],
            gravity=spec["gravity"],
            size=spec["size"][0] + rng.random() * (spec["size"][1] - spec["size"][0]),
            color=palette[index % len(palette)],
            life=spec["life"][0] + rng.random() * (spec["life"][1] - spec["life"][0]),
            rect=spec["rect"], angle=rng.random() * math.tau, spin=(rng.random() - 0.5) * 14,
        ))
    reappear = SWELL_MS + spec["gap"]
    duration = max(SWELL_MS + max(s.life for s in sparks), reappear + REAPPEAR_MS, reappear + COUNT_MS)
    return Effect(kind, key, value, tuple(sparks), duration, previous)


def _reappear_scale(fraction):
    for (t0, s0), (t1, s1) in zip(REAPPEAR_KEYS, REAPPEAR_KEYS[1:]):
        if fraction <= t1:
            k = (fraction - t0) / (t1 - t0)
            k = k * k * (3 - 2 * k)
            return s0 + (s1 - s0) * k
    return 1.0


def frame(effect, t):
    """State at `t` ms: the animated ring (a render.RingOverride) and the visible particles."""
    gap = KINDS[effect.kind]["gap"]
    reappear = SWELL_MS + gap
    if t < SWELL_MS:
        k = max(0.0, t) / SWELL_MS
        ring = render.RingOverride(effect.key, 1 + (SWELL_SCALE - 1) * k * k, True, effect.previous)
    elif t < reappear:
        ring = render.RingOverride(effect.key, 0.0, False, 0)
    else:
        elapsed = t - reappear
        scale = _reappear_scale(min(1.0, elapsed / REAPPEAR_MS))
        shown = None if effect.value is None else effect.value * min(1.0, elapsed / COUNT_MS)
        ring = render.RingOverride(effect.key, scale, True, shown)
    particles = []
    since_ms = t - SWELL_MS
    since = since_ms / 1000
    for spark in effect.sparks:
        # A small tolerance: float sums left an invisible 1e-16 alpha on the last frame.
        if since_ms < 0 or since_ms >= spark.life - 1e-6:
            continue
        alpha = 1 - since_ms / spark.life
        size = spark.size if spark.rect else spark.size * (0.6 + 0.4 * alpha)
        particles.append(Particle(
            x=spark.x0 + spark.vx * since,
            y=spark.y0 + spark.vy * since + spark.gravity * since * since / 2,
            size=size, color=spark.color, alpha=alpha,
            angle=spark.angle + spark.spin * since, rect=spark.rect,
        ))
    return ring, particles


def _rgba(color, alpha):
    color = color.lstrip("#")
    return (int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16), round(255 * alpha))


def draw_particles(particles, size, origin, scale):
    """RGBA layer of `size` (physical px) with the particles around `origin` (physical px)."""
    ss = SUPERSAMPLE
    layer = Image.new("RGBA", (size[0] * ss, size[1] * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    ox, oy = origin[0] * ss, origin[1] * ss
    unit = scale * ss
    for p in particles:
        cx, cy, fill = ox + p.x * unit, oy + p.y * unit, _rgba(p.color, p.alpha)
        if p.rect:
            # A strip twice as long as it is wide, spinning.
            half_l, half_w = p.size * unit, p.size * unit / 2
            ca, sa = math.cos(p.angle), math.sin(p.angle)
            corners = [(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
                       for dx, dy in ((-half_l, -half_w), (half_l, -half_w), (half_l, half_w), (-half_l, half_w))]
            draw.polygon(corners, fill=fill)
        else:
            r = p.size * unit
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)
    return layer.resize(size, Image.Resampling.BOX)
