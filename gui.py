"""Full-screen 3D-style flower bloom animation."""
import math
import time
import tkinter as tk

from PIL import Image, ImageDraw, ImageFilter, ImageTk

import flowers


COLORS = {
    "red": (239, 68, 68),
    "dred": (153, 27, 27),
    "pink": (236, 72, 153),
    "lpink": (249, 168, 212),
    "yellow": (250, 204, 21),
    "gold": (245, 158, 11),
    "orange": (251, 146, 60),
    "brown": (146, 64, 14),
    "dbrown": (120, 53, 15),
    "green": (34, 128, 62),
    "lgreen": (101, 163, 13),
    "white": (248, 250, 252),
}

BLOOM_DURATION = 4.8
CAMERA_TILT = 0.42


def _shade(color, amount):
    return tuple(max(0, min(255, int(channel * amount))) for channel in color)


def _render_flower_frame(width, height, bloom, angle):
    image = Image.new("RGBA", (width, height), (5, 8, 7, 255))
    center_x = width / 2
    scale = min(width * 0.28, height * 0.34)
    origin_y = height * 0.40

    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow, "RGBA")
    glow_draw.ellipse(
        (center_x - scale * 1.5, origin_y - scale * 1.1,
         center_x + scale * 1.5, origin_y + scale * 0.9),
        fill=(38, 73, 43, 58),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(max(24, int(scale * 0.42))))
    image = Image.alpha_composite(image, glow)

    ca, sa = math.cos(angle), math.sin(angle)
    ct, st = math.cos(CAMERA_TILT), math.sin(CAMERA_TILT)
    camera_distance = 6.5
    projected = []

    for x, y, z, color_name, shade in flowers.build("rose", bloom=bloom):
        x_rotated = x * ca + z * sa
        z_rotated = -x * sa + z * ca
        y_camera = y * ct - z_rotated * st
        depth = y * st + z_rotated * ct
        perspective = camera_distance / (camera_distance - depth)
        screen_x = center_x + x_rotated * scale * perspective
        screen_y = origin_y - y_camera * scale * perspective

        base_color = COLORS[color_name]
        light = 0.58 + 0.42 * shade + 0.08 * max(0.0, depth)
        color = _shade(base_color, light)
        radius = max(2, int(scale * (0.020 + 0.012 * shade) * perspective))
        projected.append((depth, screen_x, screen_y, radius, color, shade))

    projected.sort(key=lambda point: point[0])
    flower_layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(flower_layer, "RGBA")
    for _, x, y, radius, color, _ in projected:
        draw.ellipse(
            (x - radius, y - radius, x + radius, y + radius),
            fill=color + (255,),
        )

    flower_layer = flower_layer.filter(ImageFilter.GaussianBlur(1.0))
    image = Image.alpha_composite(image, flower_layer)
    return image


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
