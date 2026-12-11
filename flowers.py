"""Flower models. Every function returns a list of 3D points:
(x, y, z, color_name, shade) with y pointing up."""
import math

TAU = 2 * math.pi
GOLDEN = math.pi * (3 - math.sqrt(5))        # ~137.5 degrees

STEM_TOP, STEM_H, BEND = -0.05, 1.6, 0.12


def stem_x(y):
    t = (STEM_TOP - y) / STEM_H
    return BEND * math.sin(t * math.pi)


# ---------- building blocks ----------
def stem():
    pts = []
    for i in range(70):
        y = STEM_TOP - STEM_H * i / 69
        for k in range(6):
            a = k * TAU / 6
            pts.append((stem_x(y) + 0.04 * math.cos(a), y,
                        0.04 * math.sin(a), "green", 0.55))
    return pts


def leaf(y0, phi, length=0.8, width=0.2):
    pts = []
    for i in range(26):
        t = i / 25
        for j in range(-6, 7):
            v = j / 6
            d = t * length
            lat = width * math.sin(t * math.pi) * v
            x = stem_x(y0) + d * math.cos(phi) - lat * math.sin(phi)
            z = d * math.sin(phi) + lat * math.cos(phi)
            y = y0 + 0.45 * d - 0.25 * d * d
            pts.append((x, y, z, "lgreen", 0.35 + 0.5 * (1 - abs(v))))
    return pts


def lean(points, angle):
    """Tilt a flower head toward the viewer (rotate around X)."""
    c, s = math.cos(angle), math.sin(angle)
    return [(x, y * c - z * s, y * s + z * c, col, sh)
            for x, y, z, col, sh in points]


def disc(radius, color_a, color_b, n=500, height=0.12):
    """Phyllotaxis (sunflower-seed) spiral using the golden angle."""
    pts = []
    for k in range(n):
        r = radius * math.sqrt(k / n)
        th = k * GOLDEN
        y = height * (1 - (r / radius) ** 2)
        for dr in (0.0, 0.012):           # tiny jitter fills gaps
            pts.append(((r + dr) * math.cos(th), y, (r + dr) * math.sin(th),
                        color_a if k % 2 else color_b,
                        0.35 + 0.5 * ((k % 5) / 4)))
    return pts


def rays(count, inner, outer, width, colors, droop=0.1, lift=0.05, offset=0.0):
    """Long thin petals radiating from the center (sunflower, daisy)."""
    pts = []
    for p in range(count):
        th = p * TAU / count + offset
        col = colors[p % len(colors)]
        for i in range(16):
            t = i / 15
            r = inner + (outer - inner) * t
            half = width * math.sin(math.pi * min(1, t * 0.9 + 0.1)) ** 0.7
            for j in range(-4, 5):
                v = j / 4
                lat = half * v
                x = r * math.cos(th) - lat * math.sin(th)
                z = r * math.sin(th) + lat * math.cos(th)
                y = lift + 0.1 * t - droop * t * t
                pts.append((x, y, z, col, 0.4 + 0.55 * t - 0.12 * abs(v)))
    return pts


def center_dome(radius, color="yellow", n=160, y0=0.0):
    pts = []
    for k in range(n):
        y = radius * (1 - k / n)
        r = math.sqrt(max(0, radius ** 2 - y ** 2))
        th = k * GOLDEN
        pts.append((r * math.cos(th), y0 + y, r * math.sin(th), color,
                    0.55 + 0.4 * (y / radius)))
    return pts


def petal_flower(petals, layers, bloom, colors, size=1.0, shrink=0.2,
                 n_theta=170, n_r=16):
    """Layered, cup-shaped petals built from a rose curve r = |cos(k*theta/2)|."""
    bloom = max(0.05, min(1.0, bloom))
    pts = []
    for L in range(layers):
        sz = size * (1 - shrink * L) * (0.35 + 0.65 * bloom)
        off = L * math.pi / petals
        lift = 0.06 * L
        col = colors[L % len(colors)]
        for i in range(n_theta):
            th = i * TAU / n_theta
            edge = abs(math.cos(petals * (th + off) / 2)) ** 0.6
            for j in range(1, n_r + 1):
                u = j / n_r
                r = u * edge * sz
                y = lift + 1.4 * (1 - bloom) * r + 0.7 * bloom * r * r
                pts.append((r * math.cos(th), y, r * math.sin(th), col,
                            (0.3 + 0.7 * u) * (1 - 0.08 * L)))
    return pts


# ---------- the flowers ----------
def rose(bloom=1.0):
    return petal_flower(5, 5, bloom, ["red", "dred"], size=0.9, shrink=0.16)


def cosmos(bloom=1.0):
    pts = petal_flower(8, 2, bloom, ["pink", "lpink"], size=1.0, shrink=0.15)
    return pts + center_dome(0.13, "yellow", y0=0.02)


def sunflower(bloom=1.0):
    b = max(0.1, bloom)
    pts = disc(0.45 * b, "brown", "dbrown")
    pts += rays(21, 0.4 * b, 1.1 * b, 0.1, ["yellow", "gold"], droop=0.12)
    pts += rays(21, 0.4 * b, 1.0 * b, 0.1, ["gold", "yellow"],
                droop=0.08, lift=0.0, offset=TAU / 42)
    return lean(pts, 0.5)


def daisy(bloom=1.0):
    b = max(0.1, bloom)
    pts = rays(18, 0.12 * b, 0.95 * b, 0.075, ["white"], droop=0.05)
    pts += center_dome(0.17 * b, "yellow", y0=0.0)
    return pts


def tulip(bloom=1.0):
    pts = []
    for i in range(220):
        th = i * TAU / 220
        petal = abs(math.cos(3 * th / 2))
        for j in range(26):
            t = j / 25
            r = 0.6 * (1 - 2.5 * (t - 0.45) ** 2) + 0.3 * bloom * t * t
            r *= 1 + 0.1 * math.cos(3 * th)
            pts.append((r * math.cos(th), 0.05 + t * 1.15, r * math.sin(th),
                        "red" if petal > 0.35 else "dred",
                        0.3 + 0.55 * petal + 0.15 * t))
    return pts


FLOWERS = {
    "rose": rose, "tulip": tulip, "sunflower": sunflower,
    "daisy": daisy, "cosmos": cosmos,
}


def build(name, bloom=1.0, with_stem=True):
    """Full flower = head + stem + two leaves."""
    pts = list(FLOWERS[name](bloom))
    if with_stem:
        pts += stem()
        pts += leaf(-0.6, 0.4)
        pts += leaf(-0.95, math.pi + 0.5)
    return pts
