from PyQt5.QtWidgets import QGraphicsScene
from PyQt5.QtGui import QPen, QColor
from PyQt5.QtCore import QPointF, Qt, pyqtSignal, QTimer
from app.wire import WireItem, PinItem
from app.components.base import BaseComponent


class CustomScene(QGraphicsScene):
    # Emitted when wire drawing starts/stops — view connects to update cursor & status bar
    wiring_started  = pyqtSignal()
    wiring_finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        # Current wire is active while the user selects a connection start pin.
        # When completed, the wire is finalized and the scene returns to normal mode.
        self.current_wire: WireItem | None = None
        self.current_wire_color = QColor("#E63946")
        self.snap_to_grid = True
        self.show_grid = True
        self.grid_size = 10
        # Default colors — overridden by _apply_theme() in the main window
        self.background_color = QColor("#1e1e24")
        self.grid_color = QColor("#2d2d38")
        self.setSceneRect(-2000, -2000, 4000, 4000)
        self._history_timer = QTimer(self)
        self._history_timer.setSingleShot(True)
        self._history_timer.setInterval(220)
        self._history_timer.timeout.connect(self._push_history_if_ready)

    # --- background ---

    def drawBackground(self, painter, rect):
        painter.fillRect(rect, self.background_color)
        if not self.show_grid:
            return

        g = self.grid_size
        left = int(rect.left()) - (int(rect.left()) % g)
        top  = int(rect.top())  - (int(rect.top()) % g)
        painter.setPen(QPen(self.grid_color, 1))
        pts = [QPointF(x, y)
               for x in range(left, int(rect.right()) + g, g)
               for y in range(top,  int(rect.bottom()) + g, g)]
        painter.drawPoints(pts)

    # --- wire management ---

    def start_wire_drawing(self, start_pin: PinItem) -> None:
        # Begin a new wire from a selected pin and show all valid targets.
        self.current_wire = WireItem(start_pin, self.current_wire_color)
        self.addItem(self.current_wire)
        start_pin.connected_wires.append(self.current_wire)
        self._set_pin_hints(True, exclude=start_pin)
        self.wiring_started.emit()

    def finish_wire_drawing(self, end_pin: PinItem) -> None:
        if not self.current_wire:
            return
        wire = self.current_wire
        # Reject same pin or same component
        if end_pin is wire.start_pin or end_pin.parentItem() is wire.start_pin.parentItem():
            self.cancel_wire_drawing()
            return

        if wire.end_pin is None:
            wire.end_pin = end_pin
            end_pin.connected_wires.append(wire)
            wire.update_path()
            self.current_wire = None
            self._set_pin_hints(False)
            self.wiring_finished.emit()
            return

        bend_x = end_pin.scenePos().x()
        bend_y = end_pin.scenePos().y()
        wire.bend_points.append((bend_x, bend_y))
        wire.update_path()

    def cancel_wire_drawing(self) -> None:
        if not self.current_wire:
            return
        wire = self.current_wire
        if wire in wire.start_pin.connected_wires:
            wire.start_pin.connected_wires.remove(wire)
        self.removeItem(wire)
        self.current_wire = None
        self._set_pin_hints(False)
        self.wiring_finished.emit()

    def _set_pin_hints(self, active: bool, exclude: PinItem = None) -> None:
        for item in self.items():
            if isinstance(item, PinItem) and item is not exclude:
                item.set_wiring_hint(active)

    # --- mouse events ---

    def mousePressEvent(self, event):
        if self.current_wire:
            items = self.items(event.scenePos())
            pin = next((i for i in items if isinstance(i, PinItem)), None)
            if pin:
                self.finish_wire_drawing(pin)
            else:
                # Click on empty canvas cancels the current wire
                self.cancel_wire_drawing()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        if self.current_wire:
            self.current_wire.update_path(event.scenePos())

    # --- helpers ---

    def _push_history_if_ready(self):
        if self.views():
            view = self.views()[0]
            window = view.window()
            if hasattr(window, 'push_history'):
                window.push_history()

    def schedule_history_push(self):
        if self._history_timer.isActive():
            self._history_timer.start(220)
        else:
            self._history_timer.start(220)

    def assign_unique_id(self, comp: BaseComponent) -> str:
        count = sum(
            1 for item in self.items()
            if isinstance(item, BaseComponent) and item.comp_type == comp.comp_type
        )
        return f"{comp.comp_type}_{count}"
