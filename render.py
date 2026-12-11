"""Rendering: z-buffer canvas, rotation, projection, ANSI output."""
import math
import os
import sys

import config

COLORS = {            # ANSI 256-color codes
    "red": 196, "dred": 124, "pink": 205, "lpink": 218,
    "yellow": 220, "gold": 214, "orange": 208, "brown": 94,
    "dbrown": 52, "green": 34, "lgreen": 71, "white": 255,
    "purple": 135, "sky": 117,
}
RESET = "\033[0m"


class Canvas:
    def __init__(self, width=None, height=None):
        self.w = width or config.WIDTH
        self.h = height or config.HEIGHT
        self.clear()

    def clear(self):
        self.depth = [[-1e9] * self.w for _ in range(self.h)]
        self.cells = [[None] * self.w for _ in range(self.h)]

    def put(self, x, y, ch, color=None, z=0.0):
        """Plot a single character (used for sun, grass, etc.)."""
        if 0 <= x < self.w and 0 <= y < self.h and z > self.depth[y][x]:
            self.depth[y][x] = z
            self.cells[y][x] = (ch, color)

    def draw(self, points, angle=0.0, tilt=None, scale=None,
             ox=None, oy=None, zoff=0.0):
        """Rotate 3D points around the Y axis, tilt the camera, project to 2D.

        points: iterable of (x, y, z, color_name, shade 0..1)
        """
        tilt = config.TILT if tilt is None else tilt
        scale = scale or config.SCALE
        ox = self.w / 2 if ox is None else ox
        oy = self.h / 2 if oy is None else oy
        ca, sa = math.cos(angle), math.sin(angle)
        ct, st = math.cos(tilt), math.sin(tilt)
        asp = config.CHAR_ASPECT
        ramp = config.RAMP
        top = len(ramp) - 2
        w, h, depth, cells = self.w, self.h, self.depth, self.cells

        for x, y, z, color, shade in points:
            xr = x * ca + z * sa                 # rotate around Y
            zr = -x * sa + z * ca
            yr = y * ct - zr * st                # tilt camera around X
            zd = y * st + zr * ct                # depth (bigger = nearer)
            sx = int(ox + xr * scale * asp + 0.5)
            sy = int(oy - yr * scale + 0.5)
            if 0 <= sx < w and 0 <= sy < h:
                zd += zoff
                if zd > depth[sy][sx]:
                    depth[sy][sx] = zd
                    near = min(1.0, max(0.0, (zd - zoff + 2.0) / 4.0))
                    b = min(1.0, max(0.0, shade * (0.55 + 0.45 * near)))
                    cells[sy][sx] = (ramp[1 + int(b * top)], color)

    def to_text(self, color=None):
        color = config.USE_COLOR if color is None else color
        lines = []
        for row in self.cells:
            out, last = [], None
            for cell in row:
                ch, col = (" ", None) if cell is None else cell
                if color and col != last:
                    out.append(RESET if col is None else f"\033[38;5;{COLORS[col]}m")
                    last = col
                out.append(ch)
            if color and last is not None:
                out.append(RESET)
            lines.append("".join(out))
        return "\n".join(lines)


# ---------- terminal helpers ----------
def init_terminal():
    os.system("")  # enables ANSI escape codes on Windows 10+


def clear_screen():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()


def hide_cursor():
    sys.stdout.write("\033[?25l")


def show_cursor():
    sys.stdout.write("\033[?25h" + RESET)
    sys.stdout.flush()


def show_frame(canvas):
    """Draw from the top-left corner without clearing (no flicker)."""
    sys.stdout.write("\033[H" + canvas.to_text() + "\n")
    sys.stdout.flush()
