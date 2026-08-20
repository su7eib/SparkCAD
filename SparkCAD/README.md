# SparkCAD

SparkCAD is a lightweight desktop CAD tool for electronics design and wiring. Built with Python and PyQt5, it focuses on realistic component layout, pin-to-pin wiring, and fast local operation.

## Key Features
- Drag and drop real components onto the canvas
- Connect pins directly with wires
- Toggle grid visibility and snap to grid
- Undo / Redo support (`Ctrl+Z` / `Ctrl+Y`)
- Copy / Paste components (`Ctrl+C` / `Ctrl+V`)
- Zoom to Fit for canvas layout
- Help overlay and wire color selection
- Save/load projects as JSON
- Export circuit as PNG image

## Available Components
- Arduino Uno R3
- Arduino Nano
- Arduino Mega 2560
- Breadboard
- LEDs (multiple colors)
- Resistors (220Ω, 1kΩ, 10kΩ, 100kΩ)
- Potentiometer
- Servo SG90
- Ultrasonic HC-SR04
- DHT11 sensor
- LCD 16x2 I2C

## Installation
1. Install Python 3.8 or later
2. Install PyQt5:

```bash
pip install PyQt5
```

3. Run the application:

```bash
python main.py
```

## Usage
- Drag and drop components from the sidebar onto the canvas.
- Click one pin and then another pin to connect a wire.
- Select a wire color from the toolbar before wiring.
- Rotate selected components with `R`.
- Delete selected components or wires with `Delete`.
- Zoom with the mouse wheel.
- Pan by dragging with the middle mouse button or `Shift + drag`.
- Use `Ctrl+C` and `Ctrl+V` to duplicate selected components.
- Use `Ctrl+Z` / `Ctrl+Y` for undo and redo.
- Use the `Zoom to Fit` button to center the board.

## Notes for Developers
- `main.py` is the application entrypoint and UI composition.
- `app/scene.py` manages the canvas, grid, and wire drawing state.
- `app/view.py` handles zoom, pan, and drag/drop placement.
- `app/components/` contains all component definitions and rendering.
- `app/ui/library_panel.py` manages component search and library display.

## Project Goals
SparkCAD aims to become a practical teaching tool for real electronics wiring, with a focus on fast local interaction, expandable component support, and a clean user workflow.
