import json
import os
import sys

# Fix for PyQt5 Qt Platform Plugin Windows error when path contains non-ASCII characters
try:
    import PyQt5
    pyqt_path = os.path.dirname(PyQt5.__file__)
    plugin_path = os.path.join(pyqt_path, "Qt5", "plugins")
    if os.path.exists(plugin_path):
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes
            
            _GetShortPathNameW = ctypes.windll.kernel32.GetShortPathNameW
            _GetShortPathNameW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
            _GetShortPathNameW.restype = wintypes.DWORD
            
            buf_size = 256
            while True:
                buf = ctypes.create_unicode_buffer(buf_size)
                needed = _GetShortPathNameW(plugin_path, buf, buf_size)
                if needed == 0:
                    break
                if needed > buf_size:
                    buf_size = needed
                    continue
                plugin_path = buf.value
                break
                
        os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = plugin_path
except Exception:
    pass

from PyQt5.QtWidgets import (QApplication, QMainWindow, QToolBar, QLabel,
                             QAction, QFileDialog, QMessageBox, QWidget,
                             QHBoxLayout, QVBoxLayout, QFrame, QPushButton,
                             QButtonGroup, QListWidget, QListWidgetItem,
                             QStackedLayout)
from PyQt5.QtGui import QPixmap, QPainter, QColor, QFont, QKeySequence, QIcon
from PyQt5.QtCore import Qt, QTimer, QRectF, QPointF

from app.scene import CustomScene
from app.view import SparkCADView
from app.ui.library_panel import CollapsibleLibraryPanel
from app.ui.property_panel import PropertyPanel
from app.ui.help_overlay import HelpOverlay
from app.ui.startup_screen import StartupScreen
from app.components import create_component, COMPONENT_REGISTRY
from app.wire import WireItem
from app.components.base import BaseComponent





class SparkCADWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SparkCAD - Arduino & Electronics Simulation")
        self.setGeometry(100, 100, 1240, 820)

        self.developer_mode = False
        self.theme = "dark"
        self.recent_file = os.path.join(os.path.dirname(__file__), "recent.json")
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e24;
            }
            QToolBar {
                background-color: #2b2b36;
                border: none;
                padding: 6px;
                spacing: 12px;
            }
            QToolButton {
                background-color: #3f3f52;
                color: #ffffff;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: bold;
                font-size: 11px;
            }
            QToolButton:hover {
                background-color: #52B788;
            }
            QToolButton:pressed {
                background-color: #40916c;
            }
            QListWidget {
                background-color: #1a1a20;
                color: #ffffff;
                border: none;
                padding: 5px;
            }
            QListWidget::item {
                background-color: #2b2b36;
                border-radius: 6px;
                margin: 4px;
                padding: 6px;
            }
            QListWidget::item:hover {
                background-color: #3f3f52;
                border: 1px solid #52B788;
            }
        """)

        # Main canvas scene and view
        # - CustomScene handles grid drawing, wire state, and undo history scheduling.
        # - SparkCADView provides interactive zoom, pan, and library drag/drop placement.
        self.scene = CustomScene()
        self.view = SparkCADView(self.scene)

        self.library_panel = CollapsibleLibraryPanel(self)
        self.library = self.library_panel.library
        self.property_panel = PropertyPanel(self)
        self.help_overlay = HelpOverlay(self)
        self.help_overlay.hide()

        self.startup_screen = StartupScreen(
            self,
            recent_projects=self._load_recent_projects(),
            on_start=self.show_workspace,
            on_open_project=self.open_project_from_path,
        )

        self.workspace_frame = QWidget(self)
        workspace_layout = QHBoxLayout(self.workspace_frame)
        workspace_layout.setContentsMargins(0, 0, 0, 0)
        workspace_layout.setSpacing(0)
        workspace_layout.addWidget(self.library_panel)
        workspace_layout.addWidget(self.view)
        workspace_layout.addWidget(self.property_panel)

        central = QWidget(self)
        self.setCentralWidget(central)
        self.stack_layout = QStackedLayout(central)
        self.stack_layout.addWidget(self.startup_screen)
        self.stack_layout.addWidget(self.workspace_frame)
        self.stack_layout.setCurrentWidget(self.startup_screen)

        self.create_actions()
        self.create_toolbar()
        self._apply_theme()

        self.statusBar().showMessage("Ready")
        self.scene.selectionChanged.connect(self.on_selection_changed)
        self.scene.wiring_started.connect(lambda: self.statusBar().showMessage("Wiring mode: choose second pin or press Esc to cancel"))
        self.scene.wiring_finished.connect(lambda: self.statusBar().showMessage("Ready"))

        # Clipboard and undo/redo history are stored in-memory for this session.
        # History snapshots are pushed after scene changes and component moves.
        self.clipboard = []
        self.history = []
        self.history_index = -1
        self._ignore_history = False

        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.periodic_update)
        self.update_timer.start(1000)

        self.push_history()

    def create_actions(self):
        self.new_act = QAction("📄 New / جديد", self)
        self.new_act.triggered.connect(self.new_layout)

        self.open_act = QAction("📂 Open / فتح", self)
        self.open_act.triggered.connect(self.open_project)

        self.save_act = QAction("💾 Save / حفظ", self)
        self.save_act.triggered.connect(self.save_project)

        self.export_act = QAction("🖼️ Export / تصدير", self)
        self.export_act.triggered.connect(self.export_image)

        self.undo_act = QAction("↩️ Undo / تراجع", self)
        self.undo_act.setShortcut(QKeySequence.Undo)
        self.undo_act.triggered.connect(self.undo)

        self.redo_act = QAction("↪️ Redo / إعادة", self)
        self.redo_act.setShortcut(QKeySequence.Redo)
        self.redo_act.triggered.connect(self.redo)

        self.copy_act = QAction("📋 Copy / نسخ", self)
        self.copy_act.setShortcut(QKeySequence.Copy)
        self.copy_act.triggered.connect(self.copy_selection)

        self.paste_act = QAction("📥 Paste / لصق", self)
        self.paste_act.setShortcut(QKeySequence.Paste)
        self.paste_act.triggered.connect(self.paste_clipboard)

    def create_toolbar(self):
        self.toolbar = QToolBar("Controls")
        self.toolbar.setMovable(False)
        self.addToolBar(self.toolbar)

        self.toolbar.addAction(self.new_act)
        self.toolbar.addAction(self.open_act)
        self.toolbar.addAction(self.save_act)
        self.toolbar.addAction(self.export_act)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.undo_act)
        self.toolbar.addAction(self.redo_act)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.copy_act)
        self.toolbar.addAction(self.paste_act)
        self.toolbar.addSeparator()

        zoom_in_act = QAction("🔍 Zoom +", self)
        zoom_in_act.triggered.connect(lambda: self.view.scale(1.15, 1.15))
        self.toolbar.addAction(zoom_in_act)

        zoom_out_act = QAction("🔎 Zoom -", self)
        zoom_out_act.triggered.connect(lambda: self.view.scale(1 / 1.15, 1 / 1.15))
        self.toolbar.addAction(zoom_out_act)

        zoom_fit_act = QAction("🎯 Center / توسيط", self)
        zoom_fit_act.triggered.connect(self.zoom_to_fit)
        self.toolbar.addAction(zoom_fit_act)

        self.grid_act = QAction("🌐 Grid / الشبكة", self)
        self.grid_act.setCheckable(True)
        self.grid_act.setChecked(True)
        self.grid_act.triggered.connect(self.toggle_grid)
        self.toolbar.addAction(self.grid_act)

        self.snap_act = QAction("🧲 Snap / محاذاة", self)
        self.snap_act.setCheckable(True)
        self.snap_act.setChecked(True)
        self.snap_act.triggered.connect(self.toggle_snap)
        self.toolbar.addAction(self.snap_act)
        self.toolbar.addSeparator()

        self.theme_act = QAction("☀️ Theme", self)
        self.theme_act.triggered.connect(self.toggle_theme)
        self.toolbar.addAction(self.theme_act)
        self.toolbar.addSeparator()

        color_label = QLabel("Wire / السلك:")
        color_label.setObjectName("colorLabel")
        color_label.setStyleSheet("font-weight: bold; margin-left: 10px; margin-right: 5px;")
        self.toolbar.addWidget(color_label)

        # Wire color selection buttons
        self.colors_dict = {
            "Red (VCC)": "#E63946",
            "Black (GND)": "#1D3557",
            "Yellow (Signal)": "#FFB703",
            "Green": "#52B788",
            "Blue": "#0077B6",
            "White": "#F8F9FA",
        }

        self.color_group = QButtonGroup(self)
        for name, hex_val in self.colors_dict.items():
            btn = QPushButton()
            btn.setFixedSize(18, 18)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {hex_val};
                    border: 2px solid #555566;
                    border-radius: 9px;
                }}
                QPushButton:checked {{
                    border: 2px solid #FFFFFF;
                }}
                QPushButton:hover {{
                    border: 2px solid #818CF8;
                }}
            """)
            btn.setCheckable(True)
            btn.setToolTip(f"Set active wire to {name}")
            if name == "Red (VCC)":
                btn.setChecked(True)

            btn.clicked.connect(lambda checked, h=hex_val: self.set_wire_color(h))
            self.toolbar.addWidget(btn)
            self.color_group.addButton(btn)

        self.toolbar.addSeparator()

        self.help_act = QAction("❓ Help / مساعدة", self)
        self.help_act.triggered.connect(self.toggle_help)
        self.toolbar.addAction(self.help_act)

    def _apply_theme(self):
        if self.theme == "light":
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #F3F4F6;
                }
                QToolBar {
                    background-color: #FFFFFF;
                    border-bottom: 1px solid #E5E7EB;
                    padding: 6px;
                    spacing: 8px;
                }
                QToolButton {
                    background-color: #F9FAFB;
                    color: #374151;
                    border: 1px solid #E5E7EB;
                    border-radius: 8px;
                    padding: 6px 12px;
                    font-weight: 600;
                    font-size: 11px;
                }
                QToolButton:hover {
                    background-color: #EEF2F6;
                    border: 1px solid #4F46E5;
                    color: #111827;
                }
                QToolButton:pressed {
                    background-color: #E5E7EB;
                }
                QToolButton:checked {
                    background-color: #4F46E5;
                    color: #FFFFFF;
                    border: 1px solid #4F46E5;
                }
                QLabel#colorLabel {
                    color: #374151;
                }
                QStatusBar {
                    background-color: #FFFFFF;
                    color: #374151;
                    border-top: 1px solid #E5E7EB;
                }
            """)
            
            # Library panel light style
            self.library_panel.content.setStyleSheet("background-color: #FFFFFF; border-right: 1px solid #E5E7EB;")
            self.library_panel.search_box.setStyleSheet("""
                QLineEdit {
                    background: #F3F4F6; color: #1F2937; border: 1px solid #E5E7EB; border-radius: 6px;
                    padding: 4px 6px; font-size: 10px;
                }
                QLineEdit:focus { border: 1px solid #4F46E5; }
            """)
            self.library.setStyleSheet("""
                QListWidget { background: #FFFFFF; border: none; }
                QListWidget::item {
                    background: #F9FAFB; border-radius: 6px;
                    color: #374151; font-size: 9px;
                    padding: 4px; margin: 3px;
                }
                QListWidget::item:hover { background: #EEF2F6; border: 1px solid #4F46E5; }
                QListWidget::item:selected { background: #EEF2F6; border: 1px solid #4F46E5; }
            """)
            self.library_panel.toggle_btn.setStyleSheet("""
                QPushButton { background: #F3F4F6; color: #4B5563; border: none; font-size: 13px; }
                QPushButton:hover { background: #4F46E5; color: #ffffff; }
            """)
            
            # Property panel light style
            self.property_panel.setStyleSheet("""
                PropertyPanel {
                    background-color: #FFFFFF;
                    color: #1F2937;
                    border-left: 1px solid #E5E7EB;
                }
                QLabel {
                    color: #374151;
                }
            """)
            self.property_panel.title_label.setStyleSheet("color: #4F46E5; font-weight: bold; font-size: 12px;")
            self.property_panel.status_label.setStyleSheet("color: #6B7280; font-size: 10px;")
            
            self.scene.background_color = QColor("#F9FAFB")
            self.scene.grid_color = QColor("#E5E7EB")
        else:
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #0F0F13;
                }
                QToolBar {
                    background-color: #16161F;
                    border-bottom: 1px solid #2B2B38;
                    padding: 6px;
                    spacing: 8px;
                }
                QToolButton {
                    background-color: #1E1E2A;
                    color: #E5E7EB;
                    border: 1px solid #2B2B38;
                    border-radius: 8px;
                    padding: 6px 12px;
                    font-weight: 600;
                    font-size: 11px;
                }
                QToolButton:hover {
                    background-color: #242432;
                    border: 1px solid #6366F1;
                    color: #FFFFFF;
                }
                QToolButton:pressed {
                    background-color: #1B1B26;
                }
                QToolButton:checked {
                    background-color: #6366F1;
                    color: #FFFFFF;
                    border: 1px solid #6366F1;
                }
                QLabel#colorLabel {
                    color: #E5E7EB;
                }
                QStatusBar {
                    background-color: #16161F;
                    color: #E5E7EB;
                    border-top: 1px solid #2B2B38;
                }
            """)
            
            # Library panel dark style
            self.library_panel.content.setStyleSheet("background-color: #16161F; border-right: 1px solid #2B2B38;")
            self.library_panel.search_box.setStyleSheet("""
                QLineEdit {
                    background: #212130; color: #ffffff; border: 1px solid #2B2B38; border-radius: 6px;
                    padding: 4px 6px; font-size: 10px;
                }
                QLineEdit:focus { border: 1px solid #6366F1; }
            """)
            self.library.setStyleSheet("""
                QListWidget { background: #16161F; border: none; }
                QListWidget::item {
                    background: #212130; border-radius: 6px;
                    color: #dddddd; font-size: 9px;
                    padding: 4px; margin: 3px;
                }
                QListWidget::item:hover { background: #2e2e42; border: 1px solid #6366F1; }
                QListWidget::item:selected { background: #2e2e42; border: 1px solid #6366F1; }
            """)
            self.library_panel.toggle_btn.setStyleSheet("""
                QPushButton { background: #212130; color: #aaaaaa; border: none; font-size: 13px; }
                QPushButton:hover { background: #6366F1; color: #ffffff; }
            """)
            
            # Property panel dark style
            self.property_panel.setStyleSheet("""
                PropertyPanel {
                    background-color: #16161F;
                    color: #E5E7EB;
                    border-left: 1px solid #2B2B38;
                }
                QLabel {
                    color: #D1D5DB;
                }
            """)
            self.property_panel.title_label.setStyleSheet("color: #52B788; font-weight: bold; font-size: 12px;")
            self.property_panel.status_label.setStyleSheet("color: #9CA3AF; font-size: 10px;")
            
            self.scene.background_color = QColor("#1e1e24")
            self.scene.grid_color = QColor("#2d2d38")
            
        self.scene.update()
        self.startup_screen.apply_theme(self.theme)

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self.theme_act.setText("☀️ Light Theme" if self.theme == "dark" else "🌙 Dark Theme")
        self._apply_theme()

    def _load_recent_projects(self):
        if not os.path.exists(self.recent_file):
            return []
        try:
            with open(self.recent_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [p for p in data if isinstance(p, str) and os.path.exists(p)]
        except Exception:
            return []

    def _save_recent_projects(self, projects):
        try:
            with open(self.recent_file, "w", encoding="utf-8") as f:
                json.dump(projects, f, indent=2)
        except Exception:
            pass

    def _add_recent_project(self, path):
        projects = self._load_recent_projects()
        if path in projects:
            projects.remove(path)
        projects.insert(0, path)
        projects = projects[:6]
        self._save_recent_projects(projects)
        self.startup_screen.update_recent(projects)

    def show_workspace(self):
        self.stack_layout.setCurrentWidget(self.workspace_frame)

    def open_project_from_path(self, filepath):
        if not filepath or not os.path.exists(filepath):
            return
        if self._load_project(filepath):
            self.show_workspace()
            self._add_recent_project(filepath)

    def _load_project(self, filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.scene.clear()
            comp_map = {}
            for comp_data in data.get("components", []):
                component = create_component(comp_data.get("type"))
                if component:
                    component.id = comp_data.get("id", "")
                    component.setPos(comp_data.get("x", 0), comp_data.get("y", 0))
                    component.setRotation(comp_data.get("rotation", 0))
                    component.set_properties(comp_data.get("properties", {}))
                    self.scene.addItem(component)
                    comp_map[component.id] = component

            for wire_data in data.get("wires", []):
                start_comp = comp_map.get(wire_data.get("start_comp_id"))
                end_comp = comp_map.get(wire_data.get("end_comp_id"))
                if start_comp and end_comp:
                    start_pin = next((p for p in start_comp.pins if p.name == wire_data.get("start_pin_name")), None)
                    end_pin = next((p for p in end_comp.pins if p.name == wire_data.get("end_pin_name")), None)
                    if start_pin and end_pin:
                        wire = WireItem(start_pin, QColor(wire_data.get("color", "#E63946")))
                        wire.end_pin = end_pin
                        self.scene.addItem(wire)
                        start_pin.connected_wires.append(wire)
                        end_pin.connected_wires.append(wire)
                        wire.update_path()

            self.push_history()
            return True
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Failed to load project:\n{exc}")
            return False



    def set_wire_color(self, hex_val):
        self.scene.current_wire_color = QColor(hex_val)
        for item in self.scene.selectedItems():
            if isinstance(item, WireItem):
                item.color = QColor(hex_val)
                item.setPen(item.pen())
                item.update()

    def toggle_snap(self, checked):
        self.scene.snap_to_grid = checked

    def toggle_grid(self, checked):
        self.scene.show_grid = checked
        self.scene.update()




    def copy_selection(self):
        self.clipboard = []
        for item in self.scene.selectedItems():
            if isinstance(item, BaseComponent):
                self.clipboard.append({
                    "type": item.comp_type,
                    "x": item.scenePos().x(),
                    "y": item.scenePos().y(),
                    "rotation": item.rotation(),
                    "properties": item.get_properties(),
                })
        self.statusBar().showMessage(f"Copied {len(self.clipboard)} component(s)")

    def paste_clipboard(self):
        if not self.clipboard:
            return
        center = self.view.mapToScene(self.view.viewport().rect().center())
        offset = 0
        self.scene.clearSelection()
        for item_data in self.clipboard:
            comp = create_component(item_data["type"])
            if comp:
                comp.set_properties(item_data.get("properties", {}))
                comp.setRotation(item_data.get("rotation", 0))
                pos = center + QPointF(offset, offset)
                if self.scene.snap_to_grid:
                    g = self.scene.grid_size
                    pos.setX(round(pos.x() / g) * g)
                    pos.setY(round(pos.y() / g) * g)
                comp.setPos(pos)
                self.scene.addItem(comp)
                comp.id = self.scene.assign_unique_id(comp)
                comp.start_drop_animation()
                comp.setSelected(True)
                offset += 20
        self.push_history()
        self.statusBar().showMessage(f"Pasted {len(self.clipboard)} component(s)")

    def _create_scene_snapshot(self):
        snapshot = {"components": [], "wires": []}
        for item in self.scene.items():
            if isinstance(item, BaseComponent):
                snapshot["components"].append({
                    "id": item.id,
                    "type": item.comp_type,
                    "x": item.scenePos().x(),
                    "y": item.scenePos().y(),
                    "rotation": item.rotation(),
                    "properties": item.get_properties(),
                })
        for item in self.scene.items():
            if isinstance(item, WireItem) and item.start_pin and item.end_pin:
                start_comp = item.start_pin.parentItem()
                end_comp = item.end_pin.parentItem()
                if isinstance(start_comp, BaseComponent) and isinstance(end_comp, BaseComponent):
                    snapshot["wires"].append({
                        "start_comp_id": start_comp.id,
                        "start_pin_name": item.start_pin.name,
                        "end_comp_id": end_comp.id,
                        "end_pin_name": item.end_pin.name,
                        "color": item.color.name(),
                    })
        return snapshot

    def restore_scene_snapshot(self, snapshot):
        self._ignore_history = True
        self.scene.clear()
        comp_map = {}
        for comp_data in snapshot.get("components", []):
            component = create_component(comp_data.get("type"))
            if component:
                component.id = comp_data.get("id", "")
                component.setPos(comp_data.get("x", 0), comp_data.get("y", 0))
                component.setRotation(comp_data.get("rotation", 0))
                component.set_properties(comp_data.get("properties", {}))
                self.scene.addItem(component)
                comp_map[component.id] = component
        for wire_data in snapshot.get("wires", []):
            start_comp = comp_map.get(wire_data.get("start_comp_id"))
            end_comp = comp_map.get(wire_data.get("end_comp_id"))
            if start_comp and end_comp:
                start_pin = next((p for p in start_comp.pins if p.name == wire_data.get("start_pin_name")), None)
                end_pin = next((p for p in end_comp.pins if p.name == wire_data.get("end_pin_name")), None)
                if start_pin and end_pin:
                    wire = WireItem(start_pin, QColor(wire_data.get("color", "#E63946")))
                    wire.end_pin = end_pin
                    self.scene.addItem(wire)
                    start_pin.connected_wires.append(wire)
                    end_pin.connected_wires.append(wire)
                    wire.update_path()
        self._ignore_history = False
        self.scene.update()
        self.update_history_actions()

    def push_history(self):
        if self._ignore_history:
            return
        snapshot = self._create_scene_snapshot()
        if self.history and snapshot == self.history[self.history_index]:
            return
        if self.history_index < len(self.history) - 1:
            self.history = self.history[:self.history_index + 1]
        self.history.append(snapshot)
        self.history_index = len(self.history) - 1
        self.update_history_actions()

    def undo(self):
        if self.history_index <= 0:
            return
        self.history_index -= 1
        self.restore_scene_snapshot(self.history[self.history_index])
        self.statusBar().showMessage("Undo")

    def redo(self):
        if self.history_index >= len(self.history) - 1:
            return
        self.history_index += 1
        self.restore_scene_snapshot(self.history[self.history_index])
        self.statusBar().showMessage("Redo")

    def update_history_actions(self):
        self.undo_act.setEnabled(self.history_index > 0)
        self.redo_act.setEnabled(self.history_index < len(self.history) - 1)

    def zoom_to_fit(self):
        rect = self.scene.itemsBoundingRect()
        if rect.isEmpty():
            return
        self.view.fitInView(rect, Qt.KeepAspectRatio)

    def toggle_help(self):
        self.help_overlay.setVisible(not self.help_overlay.isVisible())
        self.help_overlay.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.help_overlay.move(
            max(20, self.width() - self.help_overlay.width() - 24),
            max(80, self.height() - self.help_overlay.height() - 40),
        )

    def on_selection_changed(self):
        selected_items = self.scene.selectedItems()
        self.property_panel.update_for_selection(selected_items)

        if len(selected_items) == 1:
            item = selected_items[0]
            if isinstance(item, BaseComponent):
                self.statusBar().showMessage(f"Selected: {item.name} ({item.comp_type})")
            elif isinstance(item, WireItem):
                self.statusBar().showMessage("Selected: Wire")
        elif len(selected_items) > 1:
            self.statusBar().showMessage(f"Selected: {len(selected_items)} items")
        else:
            self.statusBar().showMessage("Ready")

    def periodic_update(self):
        self.scene.update()
        self.refresh_library_icons()

    def refresh_library_icons(self):
        self.library_panel.refresh_icons()

    def new_layout(self):
        answer = QMessageBox.question(self, "New Layout",
                                      "Clear canvas and start a new layout?",
                                      QMessageBox.Yes | QMessageBox.No)
        if answer == QMessageBox.Yes:
            self.scene.clear()
            self.push_history()

    def save_project(self):
        filepath, _ = QFileDialog.getSaveFileName(self, "Save Project", "", "SparkCAD Project (*.json)")
        if not filepath:
            return

        payload = {"components": [], "wires": []}
        for item in self.scene.items():
            if isinstance(item, BaseComponent):
                payload["components"].append({
                    "id": item.id,
                    "type": item.comp_type,
                    "x": item.scenePos().x(),
                    "y": item.scenePos().y(),
                    "rotation": item.rotation(),
                    "properties": item.get_properties(),
                })

        for item in self.scene.items():
            if isinstance(item, WireItem) and item.start_pin and item.end_pin:
                start_comp = item.start_pin.parentItem()
                end_comp = item.end_pin.parentItem()
                if isinstance(start_comp, BaseComponent) and isinstance(end_comp, BaseComponent):
                    payload["wires"].append({
                        "start_comp_id": start_comp.id,
                        "start_pin_name": item.start_pin.name,
                        "end_comp_id": end_comp.id,
                        "end_pin_name": item.end_pin.name,
                        "color": item.color.name(),
                    })

        try:
            with open(filepath, "w", encoding="utf-8") as file:
                json.dump(payload, file, indent=4)
            QMessageBox.information(self, "Success", "Project saved successfully!")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Failed to save project:\n{exc}")

    def open_project(self):
        filepath, _ = QFileDialog.getOpenFileName(self, "Open Project", "", "SparkCAD Project (*.json)")
        if not filepath:
            return

        try:
            with open(filepath, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.scene.clear()
            comp_map = {}
            for comp_data in data.get("components", []):
                component = create_component(comp_data.get("type"))
                if component:
                    component.id = comp_data.get("id", "")
                    component.setPos(comp_data.get("x", 0), comp_data.get("y", 0))
                    component.setRotation(comp_data.get("rotation", 0))
                    component.set_properties(comp_data.get("properties", {}))
                    self.scene.addItem(component)
                    comp_map[component.id] = component

            for wire_data in data.get("wires", []):
                start_comp = comp_map.get(wire_data.get("start_comp_id"))
                end_comp = comp_map.get(wire_data.get("end_comp_id"))
                if start_comp and end_comp:
                    start_pin = next((p for p in start_comp.pins if p.name == wire_data.get("start_pin_name")), None)
                    end_pin = next((p for p in end_comp.pins if p.name == wire_data.get("end_pin_name")), None)
                    if start_pin and end_pin:
                        wire = WireItem(start_pin, QColor(wire_data.get("color", "#E63946")))
                        wire.end_pin = end_pin
                        self.scene.addItem(wire)
                        start_pin.connected_wires.append(wire)
                        end_pin.connected_wires.append(wire)
                        wire.update_path()

            self.push_history()
            QMessageBox.information(self, "Success", "Project loaded successfully!")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Failed to load project:\n{exc}")

    def export_image(self):
        filepath, _ = QFileDialog.getSaveFileName(self, "Export Image", "", "PNG Image (*.png)")
        if not filepath:
            return

        rect = self.scene.itemsBoundingRect()
        if rect.isEmpty():
            QMessageBox.warning(self, "Empty Canvas", "There is nothing on the canvas to export.")
            return

        rect.adjust(-30, -30, 30, 30)
        pixmap = QPixmap(int(rect.width()), int(rect.height()))
        pixmap.fill(QColor("#1e1e24"))

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        self.scene.render(painter, QRectF(pixmap.rect()), rect)
        painter.end()

        if pixmap.save(filepath):
            QMessageBox.information(self, "Success", "Canvas exported as image successfully!")
        else:
            QMessageBox.critical(self, "Error", "Failed to save image file.")


if __name__ == '__main__':
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 9))

    icon_path = os.path.join(os.path.dirname(__file__), "images", "Logo.png")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    window = SparkCADWindow()
    if os.path.exists(icon_path):
        window.setWindowIcon(QIcon(icon_path))
    window.show()
    sys.exit(app.exec_())
