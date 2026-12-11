# Flower Studio

A graphical 3D flower viewer with a flower picker.

## Run
    python main.py

The app opens a window where you can choose Rose, Tulip, Sunflower, Daisy, or
Cosmos. You can rotate the selected flower or play a bloom animation. Tkinter
is included with standard Python on Windows.

## Features
- 5 flowers: rose, tulip, sunflower, daisy, cosmos
- Graphical flower selector and rendered 3D point-cloud artwork
- Rotating view and bloom animation
- No terminal interaction required

## How it works
1. Each flower is a cloud of 3D points (math: rose curves, golden-angle spirals).
2. `render.Canvas.draw` rotates points around Y, tilts the camera, projects to 2D.
3. The z-buffer keeps only the nearest point per character cell.
4. Brightness = surface shade x depth, mapped to a character in the ramp.

## Files
config.py (settings) | flowers.py (models) | render.py (3D engine)
animate.py (animations) | garden.py (scene) | main.py (menu)
