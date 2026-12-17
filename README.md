# Flower Studio

A relaxing, full-screen flower viewer with a softly lit garden backdrop and an
interactive flower picker.

## Run
    python main.py

The app opens with a rotating rose. Choose a flower from the garden panel, or
use the Left and Right arrow keys to browse. Press Space or the Pause button to
stop or resume the rotation, F11 to toggle full screen, and Escape or the close
button to exit. Tkinter is included with standard Python on Windows.

## Features
- A soft, atmospheric garden background with subtle lights and texture
- Shaded, rotating rose, tulip, sunflower, daisy, and cosmos blooms
- A clear flower picker and pause/resume controls
- Responsive full-screen presentation
- No terminal interaction required

## How it works
1. Each flower is a cloud of 3D points (math: rose curves, golden-angle spirals).
2. `render.Canvas.draw` rotates points around Y, tilts the camera, projects to 2D.
3. The z-buffer keeps only the nearest point per character cell.
4. Brightness = surface shade x depth, mapped to a character in the ramp.

## Files
config.py (settings) | flowers.py (models) | render.py (3D engine)
animate.py (animations) | garden.py (scene) | main.py (menu)
