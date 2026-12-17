import math
import tkinter as tk
import random

from PIL import Image, ImageDraw, ImageFilter, ImageTk


FLOWER_DETAILS = {
    "rose": ("Rose", "Deep red layered petals"),
    "tulip": ("Tulip", "Tall red cup-shaped bloom"),
    "sunflower": ("Sunflower", "Golden petals around a brown center"),
    "daisy": ("Daisy", "White petals with a yellow center"),
    "cosmos": ("Cosmos", "Soft pink petals with a gold center"),
}

FLOWER_STYLES = {
    "rose": {
        "colors": ((170, 24, 48), (235, 58, 76)),
        "petals": 14, "layers": 8, "spread": 0.72, "width": 0.24,
    },
    "tulip": {
        "colors": ((157, 30, 55), (239, 85, 91)),
        "petals": 7, "layers": 3, "spread": 0.78, "width": 0.34,
    },
    "sunflower": {
        "colors": ((238, 157, 25), (255, 215, 72)),
        "petals": 24, "layers": 2, "spread": 0.94, "width": 0.13,
        "center": (100, 57, 34),
    },
    "daisy": {
        "colors": ((215, 226, 218), (255, 255, 247)),
        "petals": 18, "layers": 1, "spread": 0.88, "width": 0.13,
        "center": (250, 192, 48),
    },
    "cosmos": {
        "colors": ((197, 91, 150), (255, 174, 207)),
        "petals": 10, "layers": 1, "spread": 0.91, "width": 0.24,
        "center": (250, 195, 86),
    },
}


class FlowerStudio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Petal Studio")
        self.configure(bg="#091410")
        self.attributes("-fullscreen", True)
        self.bind("<Escape>", lambda event: self.destroy())
        self.bind("<F11>", self._toggle_fullscreen)
        self.bind("<space>", self._toggle_animation)
        self.bind("<Left>", lambda event: self._select_adjacent(-1))
        self.bind("<Right>", lambda event: self._select_adjacent(1))

        self.selected = tk.StringVar(value="rose")
        self.angle = 0.55
        self.animation_id = None
        self.is_playing = True
        self._background_cache = {}
        self._flower_buttons = []
        self._pause_bounds = None
        self._close_bounds = None

        self.canvas = tk.Canvas(
            self,
            bg="#091410",
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda event: self.draw_flower())
        self.canvas.bind("<Button-1>", self._handle_click)
        self.photo = None

        self.after(100, self._rotate_step)

    def _rotate_step(self):
        if not self.is_playing:
            return
        self.angle += 0.055
        self.draw_flower()
        self.animation_id = self.after(40, self._rotate_step)

    def _toggle_animation(self, event=None):
        self.is_playing = not self.is_playing
        if self.is_playing:
            self._rotate_step()
        elif self.animation_id is not None:
            self.after_cancel(self.animation_id)
            self.animation_id = None
            self.draw_flower()

    def _toggle_fullscreen(self, event=None):
        fullscreen = not self.attributes("-fullscreen")
        self.attributes("-fullscreen", fullscreen)
        return "break"

    def _select_flower(self, name):
        self.selected.set(name)
        self.draw_flower()

    def _select_adjacent(self, step):
        names = list(FLOWER_DETAILS)
        index = names.index(self.selected.get())
        self._select_flower(names[(index + step) % len(names)])
        return "break"

    def _handle_click(self, event):
        for name, bounds in self._flower_buttons:
            x1, y1, x2, y2 = bounds
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self._select_flower(name)
                return

        if self._pause_bounds:
            x1, y1, x2, y2 = self._pause_bounds
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self._toggle_animation()
                return

        if self._close_bounds:
            x1, y1, x2, y2 = self._close_bounds
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self.destroy()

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
            canvas.create_image(0, 0, image=self.photo, anchor="nw")
        self._draw_interface(width, height)

    def _background(self, width, height):
        key = (width, height)
        if key in self._background_cache:
            return self._background_cache[key].copy()

        image = Image.new("RGBA", key, (0, 0, 0, 255))
        draw = ImageDraw.Draw(image, "RGBA")
        for y in range(height):
            t = y / max(1, height - 1)
            color = (
                int(7 + 7 * t),
                int(19 + 17 * t),
                int(18 + 14 * t),
                255,
            )
            draw.line((0, y, width, y), fill=color)

        glow = Image.new("RGBA", key, (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow, "RGBA")
        glow_draw.ellipse(
            (width * 0.20, height * 0.08, width * 0.82, height * 0.82),
            fill=(42, 105, 78, 70),
        )
        glow = glow.filter(ImageFilter.GaussianBlur(max(30, int(width * 0.07))))
        image = Image.alpha_composite(image, glow)

        draw = ImageDraw.Draw(image, "RGBA")
        rng = random.Random(731)
        for _ in range(max(35, width // 22)):
            x = rng.randrange(width)
            y = rng.randrange(height)
            radius = rng.choice((1, 1, 2))
            draw.ellipse(
                (x, y, x + radius, y + radius),
                fill=(186, 218, 183, rng.randrange(18, 58)),
            )

        self._background_cache = {key: image}
        return image.copy()

    def _rounded_rectangle(self, canvas, x1, y1, x2, y2, radius=14, **kwargs):
        radius = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
        points = [
            x1 + radius, y1, x2 - radius, y1, x2, y1,
            x2, y1 + radius, x2, y2 - radius, x2, y2,
            x2 - radius, y2, x1 + radius, y2, x1, y2,
            x1, y2 - radius, x1, y1 + radius, x1, y1,
        ]
        return canvas.create_polygon(points, smooth=True, splinesteps=12, **kwargs)

    def _draw_interface(self, width, height):
        canvas = self.canvas
        self._flower_buttons = []
        canvas.create_oval(35, 29, 66, 60, fill="#d2f29b", outline="")
        canvas.create_text(50, 45, text="✿", fill="#183323",
                           font=("Segoe UI Symbol", 17, "bold"))
        canvas.create_text(
            78, 39, text="PETAL STUDIO", anchor="w",
            fill="#f3f5e9", font=("Segoe UI", 13, "bold"),
        )
        canvas.create_text(
            78, 58, text="A little corner of calm", anchor="w",
            fill="#a5b8a7", font=("Segoe UI", 9),
        )

        right = width - 34
        self._close_bounds = (right - 43, 29, right, 61)
        self._rounded_rectangle(
            canvas, right - 43, 29, right, 61, radius=12,
            fill="#ffffff", outline="#ffffff",
        )
        canvas.create_text(
            right - 21, 45, text="×", fill="#23372c",
            font=("Segoe UI", 17),
        )

        self._pause_bounds = (right - 168, 29, right - 54, 61)
        self._rounded_rectangle(
            canvas, right - 168, 29, right - 54, 61, radius=12,
            fill="#ffffff", outline="#ffffff",
        )
        status = "Ⅱ  PAUSE" if self.is_playing else "▶  RESUME"
        canvas.create_text(
            right - 111, 45, text=status, fill="#23372c",
            font=("Segoe UI", 9, "bold"),
        )

        canvas.create_text(
            width / 2, height * 0.145, text="GROW A LITTLE JOY",
            fill="#eaf1dd", font=("Segoe UI", 11, "bold"),
        )
        canvas.create_line(
            width / 2 - 62, height * 0.17, width / 2 + 62, height * 0.17,
            fill="#88a98c", width=1,
        )

        panel_top = height - 126
        self._rounded_rectangle(
            canvas, 22, panel_top, width - 22, height - 20, radius=20,
            fill="#14231f", outline="#365044", width=1,
        )
        canvas.create_text(
            42, panel_top + 20, text="YOUR GARDEN",
            anchor="w", fill="#e9f1e4", font=("Segoe UI", 9, "bold"),
        )
        canvas.create_text(
            width - 42, panel_top + 20, text="←  →  TO EXPLORE   ·   SPACE TO PAUSE",
            anchor="e", fill="#92a898", font=("Segoe UI", 8),
        )

        names = list(FLOWER_DETAILS)
        available = max(0, width - 100)
        card_width = min(142, max(66, (available - 4 * 9) / len(names)))
        gap = 9
        total = len(names) * card_width + (len(names) - 1) * gap
        start = (width - total) / 2
        card_y1, card_y2 = panel_top + 36, height - 32

        for index, name in enumerate(names):
            x1 = start + index * (card_width + gap)
            x2 = x1 + card_width
            selected = self.selected.get() == name
            self._flower_buttons.append((name, (x1, card_y1, x2, card_y2)))
            self._rounded_rectangle(
                canvas, x1, card_y1, x2, card_y2, radius=11,
                fill="#294237" if selected else "#1a2c25",
                outline="#c8e59e" if selected else "#294237",
                width=1,
            )
            title, subtitle = FLOWER_DETAILS[name]
            canvas.create_oval(
                x1 + 11, card_y1 + 11, x1 + 20, card_y1 + 20,
                fill="#c8e59e" if selected else "#718a78", outline="",
            )
            canvas.create_text(
                x1 + 27, card_y1 + 16, text=title.upper(), anchor="w",
                fill="#f2f4e9" if selected else "#b8c5b7",
                font=("Segoe UI", 8, "bold"),
            )
            canvas.create_text(
                x1 + 12, card_y1 + 39, text=subtitle, anchor="w",
                fill="#a8b9aa", font=("Segoe UI", 7),
                width=max(44, card_width - 22),
            )

    def _draw_realistic_flower(self, width, height, scale):
        image = self._background(width, height)
        draw = ImageDraw.Draw(image, "RGBA")

        cx = width * 0.50
        head_y = height * 0.39
        size = min(width * 0.19, height * 0.27)
        stem_width = max(8, int(size * 0.075))
        flower_name = self.selected.get()
        style = FLOWER_STYLES[flower_name]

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
            fill=style["colors"][-1] + (58,),
        )
        shadow = shadow.filter(ImageFilter.GaussianBlur(size * 0.12))
        image = Image.alpha_composite(image, shadow)

        petals = []
        view = math.sin(self.angle)
        rng = random.Random(731)

        for layer in range(style["layers"] - 1, -1, -1):
            if style["layers"] == 1:
                radius = size * style["spread"]
            else:
                radius = size * (
                    0.20 + layer * (style["spread"] - 0.20) /
                    (style["layers"] - 1)
                )
            count = style["petals"]
            lift = layer * size * 0.018
            for i in range(count):
                if flower_name == "tulip":
                    angle = i * math.pi / (count - 1) + self.angle * 0.10
                else:
                    angle = (
                        i * math.tau / count
                        + self.angle * (0.12 + layer * 0.012)
                        + layer * math.pi / count
                    )
                length = radius * (0.78 + 0.12 * math.sin(i * 2.1 + layer))
                width_scale = radius * style["width"]
                distortion = 0.78 + 0.22 * abs(math.cos(angle + view))

                base_x = cx + math.cos(angle) * radius * 0.16 * view
                base_y = head_y + lift - math.sin(angle) * radius * 0.05
                tip_x = cx + math.cos(angle) * length * distortion
                tip_scale = 0.92 if flower_name == "tulip" else 0.72
                tip_y = head_y - math.sin(angle) * length * tip_scale + lift * 0.25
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
                shade = 0.72 + 0.28 * ((depth + 1) / 2)
                shade *= 0.94 + 0.06 * (layer + 1) / style["layers"]
                palette = style["colors"]
                base_rgb = palette[(i + layer) % len(palette)]
                base = tuple(int(channel * shade) for channel in base_rgb) + (255,)
                petals.append((depth, points, base))

        petals.sort(key=lambda item: item[0])
        draw = ImageDraw.Draw(image, "RGBA")
        for _, points, base in petals:
            draw.polygon(points, fill=base)

            cx1 = sum(p[0] for p in points) / len(points)
            cy1 = sum(p[1] for p in points) / len(points)
            tip = points[2]
            vein_color = (255, 232, 198, 72) if flower_name != "rose" else (255, 145, 145, 92)
            draw.line(
                [points[0], tip, cx1, cy1],
                fill=vein_color,
                width=max(1, int(size * 0.006)),
            )

        center = style.get("center")
        if center:
            center_radius = size * (0.29 if flower_name == "sunflower" else 0.20)
            draw.ellipse(
                (cx - center_radius, head_y - center_radius * 0.72,
                 cx + center_radius, head_y + center_radius * 0.72),
                fill=center,
                outline=tuple(max(0, channel - 24) for channel in center),
                width=max(1, int(size * 0.012)),
            )
            if flower_name == "sunflower":
                for _ in range(95):
                    theta = rng.random() * math.tau
                    radius = center_radius * math.sqrt(rng.random())
                    dot_x = cx + math.cos(theta) * radius
                    dot_y = head_y + math.sin(theta) * radius * 0.68
                    dot_radius = max(1, size * 0.004)
                    draw.ellipse(
                        (dot_x - dot_radius, dot_y - dot_radius,
                         dot_x + dot_radius, dot_y + dot_radius),
                        fill=(218, 157, 82, 190),
                    )

        highlight = Image.new("RGBA", image.size, (0, 0, 0, 0))
        highlight_draw = ImageDraw.Draw(highlight, "RGBA")
        highlight_color = style["colors"][-1] + (48,)
        highlight_draw.ellipse(
            (cx - size * 0.48, head_y - size * 0.52,
             cx - size * 0.06, head_y - size * 0.18),
            fill=highlight_color,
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
