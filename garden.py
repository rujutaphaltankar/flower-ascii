"""Random garden scene: sun, grass, and several flowers."""
import math
import random

import flowers
from render import Canvas


def draw_sun(canvas, cx, cy, r=4):
    for dy in range(-r, r + 1):
        for dx in range(-2 * r, 2 * r + 1):
            d = (dx / 2) ** 2 + dy ** 2
            if d <= r * r:
                canvas.put(cx + dx, cy + dy, "@" if d < (r - 1) ** 2 else "O",
                           "yellow", z=-50)
    for k in range(12):                              # rays
        a = k * math.tau / 12
        for s in (r + 1.5, r + 2.5):
            canvas.put(int(cx + 2 * s * math.cos(a)), int(cy + s * math.sin(a)),
                       "*", "gold", z=-50)


def build_garden(seed=None):
    rng = random.Random(seed)
    c = Canvas()
    ground = c.h - 4

    draw_sun(c, c.w - 10, 5)

    for y in range(ground, c.h):                     # grass
        for x in range(c.w):
            c.put(x, y, rng.choice("\"'`,;|/\\"),
                  rng.choice(["green", "lgreen"]), z=-40)

    names = list(flowers.FLOWERS)
    count = 5
    margin = 8
    slot = (c.w - 2 * margin) / count
    for i in range(count):
        name = rng.choice(names)
        scale = rng.uniform(4.5, 8.0)
        ox = margin + (i + rng.uniform(0.25, 0.75)) * slot
        oy = ground - 1.65 * scale                   # stem bottom touches grass
        pts = flowers.build(name, bloom=rng.uniform(0.8, 1.0))
        c.draw(pts, angle=rng.uniform(0, math.tau), tilt=0.45,
               scale=scale, ox=ox, oy=oy, zoff=scale * 2)
    return c
