# SparkCAD - Project Plan

## Current Progress
- Core application built with PyQt5 and QGraphicsScene/QGraphicsView.
- Component library with searchable categories and vector-rendered icons.
- Interactive wiring system with pin-to-pin connections and orthogonal routing.
- Undo/Redo history for canvas edits (JSON snapshot-based).
- Copy/Paste support for components.
- Export to PNG and save/load JSON projects.
- Help overlay and toolbar-based wire color selection.
- Dark/Light theme toggle with full stylesheet support.
- Startup screen with recent project list.
- Properties panel for editing position, rotation, and component-specific values.

## Completed Feature List

### Core Application
- [x] PyQt5 shell with QGraphicsScene / QGraphicsView
- [x] Dark/Light theme toggle
- [x] Startup screen with recent project list
- [x] Stacked layout for startup to workspace transition
- [x] QMainWindow toolbar with all actions

### Canvas and Interaction
- [x] Dot-grid background with toggle and configurable size
- [x] Snap-to-grid for placement and paste
- [x] Zoom In / Out / Fit (toolbar and mouse wheel)
- [x] Pan (middle-mouse or Shift+drag)
- [x] Rubber-band multi-select

### Components (all vector-rendered)
- [x] Arduino Uno R3, Nano, Mega 2560
- [x] ESP32 DevKit V1
- [x] Breadboard
- [x] LEDs (Red, Green, Blue, Yellow, Orange) - double-click to cycle
- [x] Resistors (220, 1k, 10k, 100k ohm) - double-click to cycle
- [x] Potentiometer
- [x] Servo SG90
- [x] Ultrasonic HC-SR04
- [x] DHT11 Temperature/Humidity Sensor
- [x] LCD 16x2 I2C
- [x] Push Button (4-pin SPST tactile)
- [x] Passive Buzzer
- [x] Photoresistor (LDR)
- [x] PIR Motion Sensor

### Wiring
- [x] Pin-to-pin wiring with Manhattan orthogonal routing
- [x] Wire color selector (6 colors in toolbar)
- [x] Wire glow when selected
- [x] Double-click wire to cycle color
- [x] Cancel with Esc or click on empty canvas
- [x] Pin hover highlight and group highlight

### Library Panel
- [x] Collapsible with animation
- [x] Categorized list with vector icons
- [x] Real-time search filter
- [x] Drag-and-drop to canvas

### Properties Panel
- [x] Shows ID, position, rotation, and pin count
- [x] Editable X, Y, Rotation fields
- [x] Editable component properties (LED color, resistor value)
- [x] Wire color and endpoint display

### Edit Operations
- [x] Undo / Redo (Ctrl+Z / Ctrl+Y)
- [x] Copy / Paste (Ctrl+C / Ctrl+V) with offset
- [x] Delete key removes components and attached wires
- [x] R key rotates 90 degrees

### File Operations
- [x] Save project as JSON
- [x] Open project from JSON
- [x] Open recent project from startup screen
- [x] Export canvas as PNG

## Bugs Fixed (Sprint 4 - 2026-07-08)

1. scene.py - AttributeError on startup: background_color and grid_color
   not initialized in __init__. Fixed by adding default QColor values.

2. main.py - zoom_to_fit(), toggle_help(), resizeEvent() defined twice.
   Removed the duplicate definitions at lines 554-569.

3. property_panel.py - Wire color not updating visually: setPen(item.pen())
   returned the old pen object. Fixed to construct a new QPen with updated color.

4. tests/test_library_search.py - Test items used 2-tuples but the function
   expects 3-tuples (category, display_name, comp_type). Updated all test data
   and added 2 new test cases (empty query, case-insensitive search).

5. library_panel.py - refresh_icons() regenerated all icons every second from
   the periodic timer. Fixed to skip items that already have a valid icon.

## Next Development Targets

### Stability and Usability
- Add keyboard shortcut for rotate counter-clockwise (Shift+R)
- Add Select All shortcut (Ctrl+A)
- Persist user preferences: last theme, snap state, window size
- Harden save/load for older project JSON formats
- Connection validator: detect missing VCC/GND or short circuits

### New Component Types
- NeoPixel / WS2812B LED strip
- OLED 128x64 I2C display
- L298N Motor Driver module
- 7-Segment Display (common cathode)
- IR Receiver (TSOP38238)
- Relay module 5V

### Education and Examples
- Guided tutorial mode (step-by-step wiring tasks with prompts)
- Built-in sample circuits: Blink LED, Servo sweep, HC-SR04 distance
- Connection validator for basic wiring mistakes

### Arabic / Bilingual Support
- Full Arabic UI labels for all panels, toolbar, and dialogs
- RTL-aware layout option
- Arabic component names in the library

### Distribution
- Package as a Windows executable using PyInstaller
- Embed all assets to avoid internet or path dependency
- GitHub Actions workflow for automated builds

### Testing
- Unit test for BaseComponent.itemChange snap behavior
- Integration test: save -> reload -> compare component count
- Undo/redo snapshot equality test
