import math
import tkinter as tk
from tkinter import ttk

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
        self.title("Flower Studio")
        self.geometry("980x680")
        self.minsize(820, 560)
        self.configure(bg="#f7f3ed")

        self.selected = tk.StringVar(value="rose")
        self.angle = 0.55
        self.bloom = 1.0
        self.animation_id = None
        self.animation_mode = None

        self._build_ui()
        self.after(100, lambda: self.show_flower("rose"))

    def _build_ui(self):
        header = tk.Frame(self, bg="#f7f3ed", height=76)
        header.pack(fill="x", padx=24, pady=(18, 8))
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Flower Studio",
            font=("Segoe UI", 26, "bold"),
            fg="#234435",
            bg="#f7f3ed",
        ).pack(side="left")

        tk.Label(
            header,
            text="Choose a flower",
            font=("Segoe UI", 11),
            fg="#667085",
            bg="#f7f3ed",
        ).pack(side="right", pady=(14, 0))

        content = tk.Frame(self, bg="#f7f3ed")
        content.pack(fill="both", expand=True, padx=24, pady=(8, 24))

        left = tk.Frame(content, bg="#ffffff", width=230, highlightthickness=1,
                        highlightbackground="#e6e1d8")
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(
            left,
            text="FLOWERS",
            font=("Segoe UI", 10, "bold"),
            fg="#8a8174",
            bg="#ffffff",
        ).pack(anchor="w", padx=18, pady=(18, 10))

        for key, (name, description) in FLOWER_DETAILS.items():
            button = tk.Button(
                left,
                text=name,
                anchor="w",
                font=("Segoe UI", 12),
                fg="#34443a",
                bg="#ffffff",
                activebackground="#edf7ef",
                activeforeground="#234435",
                relief="flat",
                cursor="hand2",
                padx=14,
                pady=8,
                command=lambda value=key: self.show_flower(value),
            )
            button.pack(fill="x", padx=10, pady=2)

        controls = tk.Frame(left, bg="#ffffff")
        controls.pack(side="bottom", fill="x", padx=14, pady=16)

        self.rotate_button = tk.Button(
            controls,
            text="Rotate",
            font=("Segoe UI", 11, "bold"),
            fg="#ffffff",
            bg="#557a62",
            activebackground="#466a53",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            pady=8,
            command=self.toggle_rotation,
        )
        self.rotate_button.pack(fill="x", pady=(0, 8))

        tk.Button(
            controls,
            text="Bloom",
            font=("Segoe UI", 11),
            fg="#34443a",
            bg="#edf2ed",
            activebackground="#dde8df",
            relief="flat",
            cursor="hand2",
            pady=8,
            command=self.animate_bloom,
        ).pack(fill="x")

        right = tk.Frame(content, bg="#ffffff", highlightthickness=1,
                         highlightbackground="#e6e1d8")
        right.pack(side="left", fill="both", expand=True, padx=(14, 0))

        self.title_label = tk.Label(
            right,
            text="Rose",
            font=("Segoe UI", 21, "bold"),
            fg="#234435",
            bg="#ffffff",
        )
        self.title_label.pack(anchor="w", padx=24, pady=(16, 0))

        self.description_label = tk.Label(
            right,
            text="Deep red layered petals",
            font=("Segoe UI", 10),
            fg="#667085",
            bg="#ffffff",
        )
        self.description_label.pack(anchor="w", padx=24)

        self.canvas = tk.Canvas(
            right,
            bg="#eef5ef",
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True, padx=24, pady=18)
        self.canvas.bind("<Configure>", lambda event: self.draw_flower())

    def show_flower(self, name):
        self.stop_animation()
        self.selected.set(name)
        display_name, description = FLOWER_DETAILS[name]
        self.title_label.config(text=display_name)
        self.description_label.config(text=description)
        self.angle = 0.55
        self.bloom = 1.0
        self.draw_flower()

    def toggle_rotation(self):
        if self.animation_mode == "rotate":
            self.stop_animation()
            return
        self.stop_animation()
        self.animation_mode = "rotate"
        self.rotate_button.config(text="Stop", bg="#a44a3f", activebackground="#8f3f36")
        self._rotate_step()

    def stop_animation(self):
        if self.animation_id is not None:
            self.after_cancel(self.animation_id)
            self.animation_id = None
        self.animation_mode = None
        if hasattr(self, "rotate_button"):
            self.rotate_button.config(
                text="Rotate",
                bg="#557a62",
                activebackground="#466a53",
            )

    def _rotate_step(self):
        if self.animation_mode != "rotate":
            return
        self.angle += 0.055
        self.draw_flower()
        self.animation_id = self.after(40, self._rotate_step)

    def animate_bloom(self):
        self.stop_animation()
        self.animation_mode = "bloom"
        self.bloom = 0.05
        self._bloom_step(0)

    def _bloom_step(self, frame):
        if self.animation_mode != "bloom":
            return
        if frame >= 36:
            self.bloom = 1.0
            self.animation_mode = None
            self.draw_flower()
            return

        t = frame / 35
        eased = t * t * (3 - 2 * t)
        self.bloom = 0.05 + 0.95 * eased
        self.draw_flower()
        self.animation_id = self.after(30, lambda: self._bloom_step(frame + 1))

    def draw_flower(self):
        if not hasattr(self, "canvas"):
            return

        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 500)
        height = max(canvas.winfo_height(), 380)

        canvas.create_rectangle(0, 0, width, height, fill="#eef5ef", outline="")
        horizon = int(height * 0.82)
        canvas.create_rectangle(0, horizon, width, height, fill="#dfeada", outline="")

        for x in range(20, width, 34):
            seed = (x * 17) % 29
            canvas.create_line(
                x, height,
                x + (seed - 14) * 0.22,
                horizon + (seed % 12),
                fill="#91a98d",
                width=1,
            )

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
        scale = min(width / 7.1, height / 5.1)
        ox = width * 0.5
        oy = height * 0.69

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
