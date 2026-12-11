# Flower Studio

A graphical 3D flower viewer with a flower picker.

## Run
    python main.py

The app opens full screen on a black background and continuously shows a
rotating rose. Press Escape to close it. Tkinter is included with standard
Python on Windows.

## Features
- A large cinematic rose with shaded petals, soft shadows, and a detailed stem
- Continuous rotation
- Full-screen black presentation
- No terminal interaction required

## How it works
1. Each flower is a cloud of 3D points (math: rose curves, golden-angle spirals).
2. `render.Canvas.draw` rotates points around Y, tilts the camera, projects to 2D.
3. The z-buffer keeps only the nearest point per character cell.
4. Brightness = surface shade x depth, mapped to a character in the ramp.

## Files
config.py (settings) | flowers.py (models) | render.py (3D engine)
animate.py (animations) | garden.py (scene) | main.py (menu)
