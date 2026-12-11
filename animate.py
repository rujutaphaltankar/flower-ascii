"""Static view, rotation, bloom animation, and frame saving."""
import math
import time

import config
import flowers
import render
from render import Canvas


def _frame(points, angle):
    c = Canvas()
    c.draw(points, angle=angle)
    return c


def static(name, angle=0.6):
    render.clear_screen()
    print(_frame(flowers.build(name), angle).to_text())


def rotate(name):
    pts = flowers.build(name)
    render.clear_screen()
    render.hide_cursor()
    angle = 0.0
    try:
        while True:
            render.show_frame(_frame(pts, angle))
            angle += 0.07
            time.sleep(config.FRAME_DELAY)
    except KeyboardInterrupt:
        pass
    finally:
        render.show_cursor()


def bloom(name, frames=70):
    render.clear_screen()
    render.hide_cursor()
    angle = 0.0
    try:
        for i in range(frames):
            t = i / (frames - 1)
            ease = t * t * (3 - 2 * t)               # smoothstep
            pts = flowers.build(name, bloom=0.05 + 0.95 * ease)
            render.show_frame(_frame(pts, angle))
            angle += 0.05
            time.sleep(config.FRAME_DELAY)
        pts = flowers.build(name)                     # keep spinning after bloom
        while True:
            render.show_frame(_frame(pts, angle))
            angle += 0.05
            time.sleep(config.FRAME_DELAY)
    except KeyboardInterrupt:
        pass
    finally:
        render.show_cursor()


def save_frame(name, canvas=None, angle=0.6):
    canvas = canvas or _frame(flowers.build(name), angle)
    path = f"{name}_frame.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(canvas.to_text(color=False))
    return path
