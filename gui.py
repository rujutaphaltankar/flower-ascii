import math
import tkinter as tk

import flowers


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

        canvas.create_rectangle(0, 0, width, height, fill="#000000", outline="")

        name = self.selected.get()
        points = flowers.build(name, bloom=self.bloom)
        self._draw_points(points, width, height)

    def _draw_points(self, points, width, height):
        canvas = self.canvas
        tilt = 0.55
        cos_tilt = math.cos(tilt)
        sin_tilt = math.sin(tilt)
        cos_angle = math.cos(self.angle)
        sin_angle = math.sin(self.angle)
        scale = min(width / 7.1, height / 4.7)
        ox = width * 0.5
        oy = height * 0.64

        projected = []
        for x, y, z, color, shade in points:
            xr = x * cos_angle + z * sin_angle
            zr = -x * sin_angle + z * cos_angle
            yr = y * cos_tilt - zr * sin_tilt
            depth = y * sin_tilt + zr * cos_tilt
            sx = ox + xr * scale
            sy = oy - yr * scale
            projected.append((depth, sx, sy, color, shade))

        projected.sort(key=lambda item: item[0])
        point_size = max(1.6, min(3.2, scale * 0.025))

        for depth, sx, sy, color, shade in projected:
            if 0 <= sx < width and 0 <= sy < height:
                hex_color = COLORS.get(color, "#64748b")
                canvas.create_oval(
                    sx - point_size,
                    sy - point_size,
                    sx + point_size,
                    sy + point_size,
                    fill=hex_color,
                    outline=hex_color,
                )
