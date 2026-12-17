# Flower Bloom

A full-screen, 3D-style rose that opens from a bud into a bloom.

## Run
    python main.py

Run `python main.py` to watch the rose bloom and gently turn. Press Escape to
close the animation. Tkinter is included with standard Python on Windows.

## Features
- A single flower on a quiet, dark background
- A smooth opening animation with perspective, depth, and soft lighting
- No menus, text, or other on-screen controls

## How it works
The rose uses curved 3D petal meshes with smooth shading. The petals open over
time while the flower turns in perspective.

## Files
flowers.py (3D flower model) | gui.py (animation and renderer) | main.py (entry point)
