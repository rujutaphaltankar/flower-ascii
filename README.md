# ASCII Flower Studio

3D flowers rendered in your terminal with ASCII characters.

## Run
    python main.py

Needs Python 3.8+ and a terminal with ANSI color support (Windows Terminal,
PowerShell, VS Code terminal, macOS/Linux terminals). No extra packages.

## Features
- 5 flowers: rose, tulip, sunflower, daisy, cosmos
- Real 3D: rotation matrix, camera tilt, z-buffer, depth shading
- Brightness ramp ` .:-=+*#%@` for shading, ANSI 256 colors
- Rotating view, bloom animation, random garden, save frame to .txt

## How it works
1. Each flower is a cloud of 3D points (math: rose curves, golden-angle spirals).
2. `render.Canvas.draw` rotates points around Y, tilts the camera, projects to 2D.
3. The z-buffer keeps only the nearest point per character cell.
4. Brightness = surface shade x depth, mapped to a character in the ramp.

## Files
config.py (settings) | flowers.py (models) | render.py (3D engine)
animate.py (animations) | garden.py (scene) | main.py (menu)
