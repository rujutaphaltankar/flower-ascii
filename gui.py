"""Full-screen 3D-style flower bloom animation."""
import math
import time
import tkinter as tk

from PIL import Image, ImageDraw, ImageFilter, ImageTk

import flowers


BLOOM_DURATION = 4.8
CAMERA_TILT = 0.42
_BACKGROUND_CACHE = {}


def _shade(color, amount):
    return tuple(max(0, min(255, int(channel * amount))) for channel in color)


def _flower_background(width, height, antialias, center_x, origin_y, scale):
    key = (width, height)
    if key in _BACKGROUND_CACHE:
        return _BACKGROUND_CACHE[key].copy()

    image = Image.new(
        "RGBA", (width * antialias, height * antialias), (5, 8, 7, 255)
    )
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow, "RGBA")
    glow_draw.ellipse(
        ((center_x - scale * 1.5) * antialias,
         (origin_y - scale * 1.1) * antialias,
         (center_x + scale * 1.5) * antialias,
         (origin_y + scale * 0.9) * antialias),
        fill=(38, 73, 43, 58),
    )
    glow = glow.filter(
        ImageFilter.GaussianBlur(max(24, int(scale * 0.42)) * antialias)
    )
    image = Image.alpha_composite(image, glow)
    _BACKGROUND_CACHE.clear()
    _BACKGROUND_CACHE[key] = image
    return image.copy()


def _render_flower_frame(width, height, bloom, angle):
    antialias = 2
    center_x = width / 2
    scale = min(width * 0.28, height * 0.34)
    origin_y = height * 0.40
    image = _flower_background(
        width, height, antialias, center_x, origin_y, scale
    )

    ca, sa = math.cos(angle), math.sin(angle)
    ct, st = math.cos(CAMERA_TILT), math.sin(CAMERA_TILT)
    camera_distance = 6.5
    surfaces = []

    def add_surface(vertices, color):
        projected = []
        for x, y, z in vertices:
            x_rotated = x * ca + z * sa
            z_rotated = -x * sa + z * ca
            y_camera = y * ct - z_rotated * st
            depth = y * st + z_rotated * ct
            perspective = camera_distance / (camera_distance - depth)
            projected.append((
                depth,
                (
                    (center_x + x_rotated * scale * perspective) * antialias,
                    (origin_y - y_camera * scale * perspective) * antialias,
                ),
            ))
        depth = sum(point[0] for point in projected) / len(projected)
        surfaces.append((
            depth,
            [point[1] for point in projected],
            color + (255,),
        ))

    def rose_petal(layer, count, index, t, across, openness):
        theta = index * math.tau / count + layer * math.pi / count + angle * 0.1
        length = (0.94 - layer * 0.135) * openness
        width = (0.29 - layer * 0.015) * openness
        radius = 0.018 + layer * 0.018 + length * t
        if t < 0.12:
            ramp = t / 0.12
            width_factor = ramp * ramp * (3 - 2 * ramp)
        elif t > 0.82:
            tip = (t - 0.82) / 0.18
            width_factor = math.sqrt(max(0.0, 1 - tip * tip))
        else:
            width_factor = 1.0
        half_width = width * width_factor
        x = math.cos(theta) * radius - math.sin(theta) * half_width * across
        z = math.sin(theta) * radius + math.cos(theta) * half_width * across
        y = layer * 0.036 + 0.15 * (1 - openness) * t
        y += 0.36 * openness * t * t
        y += 0.075 * openness * (1 - across * across) * math.sin(math.pi * t)
        return x, y, z

    open_amount = 0.08 + 0.92 * max(0.05, min(1.0, bloom))
    petal_colors = (
        (126, 16, 36),
        (157, 21, 43),
        (187, 27, 49),
        (215, 37, 55),
        (235, 62, 70),
    )
    across_steps = 10
    length_steps = 14
    length_bands = 4

    for layer, count in enumerate((9, 8, 7, 6, 5)):
        for index in range(count):
            grid = [
                [
                    rose_petal(
                        layer,
                        count,
                        index,
                        step / length_steps,
                        -1 + 2 * across_step / across_steps,
                        open_amount,
                    )
                    for across_step in range(across_steps + 1)
                ]
                for step in range(length_steps + 1)
            ]
            for band in range(length_bands):
                start = band * length_steps // length_bands
                end = (band + 1) * length_steps // length_bands
                t_mid = (start + end) / (2 * length_steps)
                for across_step in range(across_steps):
                    across_mid = -1 + 2 * (across_step + 0.5) / across_steps
                    vertices = [
                        grid[step][across_step]
                        for step in range(start, end + 1)
                    ]
                    vertices.extend(
                        grid[step][across_step + 1]
                        for step in range(end, start - 1, -1)
                    )
                    light = (
                        0.66
                        + 0.20 * (1 - abs(across_mid))
                        + 0.10 * math.sin(math.pi * t_mid)
                        + 0.08 * max(0.0, -0.45 * math.cos(index * math.tau / count) + 0.6)
                    )
                    add_surface(vertices, _shade(petal_colors[layer], light))

    stem_segments = 48
    stem_sides = 10
    stem_rings = []
    for segment in range(stem_segments):
        t = segment / (stem_segments - 1)
        y = flowers.STEM_TOP - flowers.STEM_H * t
        radius = 0.045 * (1 - 0.2 * t)
        stem_rings.append([
            (
                flowers.stem_x(y) + radius * math.cos(side * math.tau / stem_sides),
                y,
                radius * math.sin(side * math.tau / stem_sides),
            )
            for side in range(stem_sides)
        ])

    for side in range(stem_sides):
        vertices = [ring[side] for ring in stem_rings]
        vertices.extend(
            ring[(side + 1) % stem_sides] for ring in reversed(stem_rings)
        )
        theta = (side + 0.5) * math.tau / stem_sides
        direction = -0.5 * math.cos(theta) + 0.65 * math.sin(theta)
        light = 0.62 + 0.34 * max(0.0, direction)
        add_surface(vertices, _shade((29, 111, 53), light))

    for y0, phi in ((-0.6, 0.4), (-0.95, math.pi + 0.5)):
        length_steps = 20
        across_steps = 10

        def leaf_point(t, across):
            distance = t * 0.8
            lateral = 0.2 * math.sin(math.pi * t) * across
            x = flowers.stem_x(y0) + distance * math.cos(phi) - lateral * math.sin(phi)
            z = distance * math.sin(phi) + lateral * math.cos(phi)
            y = y0 + 0.45 * distance - 0.25 * distance * distance
            y += 0.025 * (1 - abs(across)) * math.sin(math.pi * t)
            return x, y, z

        grid = [
            [
                leaf_point(
                    step / length_steps,
                    -1 + 2 * across_step / across_steps,
                )
                for across_step in range(across_steps + 1)
            ]
            for step in range(length_steps + 1)
        ]
        for across_step in range(across_steps):
            vertices = [row[across_step] for row in grid]
            vertices.extend(
                row[across_step + 1] for row in reversed(grid)
            )
            across_mid = -1 + 2 * (across_step + 0.5) / across_steps
            light = 0.68 + 0.20 * (1 - abs(across_mid))
            if abs(across_mid) < 0.2:
                light += 0.12
            add_surface(vertices, _shade((60, 142, 65), light))

    surfaces.sort(key=lambda surface: surface[0])
    draw = ImageDraw.Draw(image, "RGBA")
    for _, polygon, color in surfaces:
        draw.polygon(polygon, fill=color)

    return image.resize((width, height), Image.Resampling.LANCZOS)


class FlowerStudio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Flower Bloom")
        self.configure(bg="#050807")
        self.attributes("-fullscreen", True)
        self.bind("<Escape>", lambda event: self.destroy())

        self.canvas = tk.Canvas(
            self,
            bg="#050807",
            highlightthickness=0,
            cursor="none",
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda event: self.draw_flower())

        self.bloom = 0.02
        self.angle = -0.5
        self.animation_started = None
        self.animation_id = None
        self.photo = None

        self.after(120, self._animate)

    def _animate(self):
        if self.animation_started is None:
            self.animation_started = time.perf_counter()

        elapsed = time.perf_counter() - self.animation_started
        progress = min(1.0, elapsed / BLOOM_DURATION)
        eased = progress * progress * (3 - 2 * progress)
        self.bloom = 0.02 + 0.98 * eased
        self.angle += 0.025
        self.draw_flower()

        if progress < 1.0:
            self.animation_id = self.after(33, self._animate)
        else:
            self.animation_id = None

    def draw_flower(self):
        if not hasattr(self, "canvas"):
            return

        width = max(self.canvas.winfo_width(), 500)
        height = max(self.canvas.winfo_height(), 380)
        image = _render_flower_frame(width, height, self.bloom, self.angle)
        self.photo = ImageTk.PhotoImage(image)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")
