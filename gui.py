import math
import tkinter as tk
import random

import flowers
from PIL import Image, ImageDraw, ImageFilter, ImageTk


COLORS = {
    "red": "#ef4444",
    "dred": "#991b1b",
    "pink": "#ec4899",
    "lpink": "#f9a8d4",
    "yellow": "#facc15",
    "gold": "#f59e0b",
    "orange": "#fb923c",
    "brown": "#92400e",
    "dbrown": "#78350f",
    "green": "#15803d",
    "lgreen": "#65a30d",
    "white": "#f8fafc",
}

FLOWER_DETAILS = {
    "rose": ("Rose", "Deep red layered petals"),
    "tulip": ("Tulip", "Tall red cup-shaped bloom"),
    "sunflower": ("Sunflower", "Golden petals around a brown center"),
    "daisy": ("Daisy", "White petals with a yellow center"),
    "cosmos": ("Cosmos", "Soft pink petals with a gold center"),
}


class FlowerStudio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Flower")
        self.configure(bg="#000000")
        self.attributes("-fullscreen", True)
        self.bind("<Escape>", lambda event: self.destroy())

        self.selected = tk.StringVar(value="rose")
        self.angle = 0.55
        self.bloom = 1.0
        self.animation_id = None
        self.animation_mode = "rotate"

        self.canvas = tk.Canvas(
            self,
            bg="#000000",
            highlightthickness=0,
            cursor="none",
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda event: self.draw_flower())
        self.photo = None

        self.after(100, self._rotate_step)

    def _rotate_step(self):
        if self.animation_mode != "rotate":
            return
        self.angle += 0.055
        self.draw_flower()
        self.animation_id = self.after(40, self._rotate_step)

    def draw_flower(self):
        if not hasattr(self, "canvas"):
            return

        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 500)
        height = max(canvas.winfo_height(), 380)
        scale = min(width / 1200, height / 900)
        self._draw_realistic_flower(width, height, scale)
        if self.photo is not None:
            canvas.create_image(width // 2, height // 2, image=self.photo)

    def _shade(self, base, amount):
        return tuple(max(0, min(255, int(v * amount))) for v in base)

    def _draw_realistic_flower(self, width, height, scale):
        image = Image.new("RGBA", (width, height), (0, 0, 0, 255))
        draw = ImageDraw.Draw(image, "RGBA")

        cx = width * 0.52
        head_y = height * 0.39
        size = min(width * 0.21, height * 0.30)
        stem_width = max(8, int(size * 0.075))

        stem_shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
        stem_shadow_draw = ImageDraw.Draw(stem_shadow, "RGBA")
        stem_shadow_draw.line(
            [(cx - size * 0.03, head_y + size * 0.7),
             (cx - size * 0.12, height * 0.76),
             (cx + size * 0.04, height + size * 0.15)],
            fill=(0, 0, 0, 180),
            width=stem_width + 12,
            joint="curve",
        )
        stem_shadow = stem_shadow.filter(ImageFilter.GaussianBlur(stem_width))
        image = Image.alpha_composite(image, stem_shadow)
        draw = ImageDraw.Draw(image, "RGBA")

        for i in range(stem_width):
            t = i / max(1, stem_width - 1)
            green = (52 + int(18 * (1 - abs(t - 0.25))), 105 + int(28 * (1 - t)),
                     58 + int(12 * (1 - t)), 255)
            offset = i - stem_width // 2
            draw.line(
                [(cx - size * 0.03 + offset,
                  head_y + size * 0.68),
                 (cx - size * 0.12 + offset,
                  height * 0.76),
                 (cx + size * 0.04 + offset,
                  height + size * 0.12)],
                fill=green,
                width=1,
                joint="curve",
            )

        self._draw_leaf(draw, cx - size * 0.18, height * 0.64,
                        size, -2.45, (40, 108, 55, 255))
        self._draw_leaf(draw, cx + size * 0.03, height * 0.77,
                        size * 0.94, -0.72, (34, 96, 49, 255))

        shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow, "RGBA")
        shadow_draw.ellipse(
            (cx - size * 0.82, head_y - size * 0.70,
             cx + size * 0.82, head_y + size * 0.72),
            fill=(255, 20, 20, 80),
        )
        shadow = shadow.filter(ImageFilter.GaussianBlur(size * 0.12))
        image = Image.alpha_composite(image, shadow)

        petals = []
        view = math.sin(self.angle)
        random.seed(731)

        for layer in range(7, -1, -1):
            radius = size * (0.20 + layer * 0.075)
            count = 14 if layer > 3 else 9
            lift = layer * size * 0.018
            for i in range(count):
                angle = i * math.tau / count + self.angle * (0.12 + layer * 0.012)
                length = radius * (0.78 + 0.12 * math.sin(i * 2.1 + layer))
                width_scale = radius * (0.24 + 0.018 * (7 - layer))
                distortion = 0.78 + 0.22 * abs(math.cos(angle + view))

                base_x = cx + math.cos(angle) * radius * 0.16 * view
                base_y = head_y + lift - math.sin(angle) * radius * 0.05
                tip_x = cx + math.cos(angle) * length * distortion
                tip_y = head_y - math.sin(angle) * length * 0.72 + lift * 0.25
                normal_x = -math.sin(angle)
                normal_y = math.cos(angle)

                points = [
                    (base_x - normal_x * width_scale * 0.22,
                     base_y - normal_y * width_scale * 0.22),
                    (base_x - normal_x * width_scale,
                     base_y - normal_y * width_scale),
                    (tip_x - normal_x * width_scale * 0.38,
                     tip_y - normal_y * width_scale * 0.38),
                    (tip_x + normal_x * width_scale * 0.38,
                     tip_y + normal_y * width_scale * 0.38),
                    (base_x + normal_x * width_scale,
                     base_y + normal_y * width_scale),
                ]

                depth = math.sin(angle)
                inner = max(0.30, min(1.0, 0.82 - layer * 0.035))
                edge = (0.42 + 0.46 * ((depth + 1) / 2))
                red = int(150 + 75 * inner)
                green = int(18 + 28 * edge)
                blue = int(22 + 24 * edge)
                highlight = 1.0 if depth > 0.28 else 0.78
                base = (red, green, blue, 255)
                petals.append((depth, points, base, highlight))

        petals.sort(key=lambda item: item[0])
        draw = ImageDraw.Draw(image, "RGBA")
        for _, points, base, highlight in petals:
            draw.polygon(points, fill=base)

            cx1 = sum(p[0] for p in points) / len(points)
            cy1 = sum(p[1] for p in points) / len(points)
            tip = points[2]
            draw.line([points[0], tip, cx1, cy1],
                      fill=(255, 95, 86, 100), width=max(1, int(size * 0.006)))

        highlight = Image.new("RGBA", image.size, (0, 0, 0, 0))
        highlight_draw = ImageDraw.Draw(highlight, "RGBA")
        highlight_draw.ellipse(
            (cx - size * 0.48, head_y - size * 0.52,
             cx - size * 0.06, head_y - size * 0.18),
            fill=(255, 155, 145, 48),
        )
        highlight = highlight.filter(ImageFilter.GaussianBlur(size * 0.08))
        image = Image.alpha_composite(image, highlight)

        vignette = Image.new("RGBA", image.size, (0, 0, 0, 0))
        vignette_draw = ImageDraw.Draw(vignette, "RGBA")
        vignette_draw.ellipse(
            (width * 0.06, height * 0.02, width * 0.94, height * 1.02),
            fill=(0, 0, 0, 0),
            outline=(0, 0, 0, 0),
        )
        for ring in range(12, 0, -1):
            inset = ring * 12 * scale
            vignette_draw.rectangle(
                (inset, inset, width - inset, height - inset),
                outline=(0, 0, 0, int(18 * (13 - ring))),
            )

        image = Image.alpha_composite(image, vignette)
        self.photo = ImageTk.PhotoImage(image)

    def _draw_leaf(self, draw, x, y, size, angle, color):
        cx = x + math.cos(angle) * size * 0.38
        cy = y + math.sin(angle) * size * 0.38
        perpendicular = angle + math.pi / 2
        length = size * 0.72
        width = size * 0.20

        polygon = []
        for side in (-1, 1):
            polygon.extend([
                (x + math.cos(perpendicular) * width * side * 0.08,
                 y + math.sin(perpendicular) * width * side * 0.08),
                (cx - math.cos(angle) * length * 0.30 +
                 math.cos(perpendicular) * width * side,
                 cy - math.sin(angle) * length * 0.30 +
                 math.sin(perpendicular) * width * side),
                (cx + math.cos(angle) * length * 0.20 +
                 math.cos(perpendicular) * width * side * 0.55,
                 cy + math.sin(angle) * length * 0.20 +
                 math.sin(perpendicular) * width * side * 0.55),
            ])
        draw.polygon(polygon, fill=color)
