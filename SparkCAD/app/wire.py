from PyQt5.QtWidgets import QGraphicsEllipseItem, QGraphicsPathItem, QGraphicsItem, QApplication
from PyQt5.QtGui import QPen, QColor, QPainterPath, QPainterPathStroker, QBrush
from PyQt5.QtCore import Qt, QPointF


def build_orthogonal_points(start: tuple, end: tuple, bend_points=None):
    x1, y1 = start
    x2, y2 = end
    if x1 == x2 or y1 == y2:
        return [(x1, y1), (x2, y2)]

    if bend_points:
        points = [(x1, y1)]
        points.extend((x, y) for x, y in bend_points)
        points.append((x2, y2))
        return points

    # Default Manhattan routing with a clean center bend.
    dx = x2 - x1
    dy = y2 - y1
    if abs(dx) >= abs(dy):
        mid_x = x1 + dx * 0.5
        return [(x1, y1), (mid_x, y1), (mid_x, y2), (x2, y2)]
    mid_y = y1 + dy * 0.5
    return [(x1, y1), (x1, mid_y), (x2, mid_y), (x2, y2)]


class PinItem(QGraphicsEllipseItem):
    NORMAL_BRUSH   = QColor("#222222")
    NORMAL_PEN     = QPen(QColor("#666666"), 1)
    HOVER_BRUSH    = QColor("#FFD700")
    HINT_PEN       = QPen(QColor("#52B788"), 2)    # shown when another wire is being drawn
    HINT_BRUSH     = QColor("#1a3322")

    def __init__(self, name: str, x: float, y: float, group: str = None, parent=None):
        super().__init__(-5, -5, 10, 10, parent)
        self.name = name
        self.group = group
        self.connected_wires: list = []
        self._wiring_hint = False

        self.setPos(x, y)
        self.setBrush(self.NORMAL_BRUSH)
        self.setPen(self.NORMAL_PEN)
        self.setAcceptHoverEvents(True)
        self.setToolTip(name)

    # --- public interface ---

    def set_wiring_hint(self, active: bool) -> None:
        self._wiring_hint = active
        if active:
            self.setBrush(self.HINT_BRUSH)
            self.setPen(self.HINT_PEN)
        else:
            self.setBrush(self.NORMAL_BRUSH)
            self.setPen(self.NORMAL_PEN)

    def update_wires(self) -> None:
        for wire in self.connected_wires:
            wire.update_path()

    # --- events ---

    def hoverEnterEvent(self, event):
        self.setBrush(self.HOVER_BRUSH)
        parent = self.parentItem()
        if self.group and hasattr(parent, "highlight_group"):
            parent.highlight_group(self.group, True)
        scene = self.scene()
        if scene and scene.views():
            view = scene.views()[0]
            if view and view.window():
                view.window().statusBar().showMessage(f"Pin: {parent.name} / {self.name}")
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        if self._wiring_hint:
            self.setBrush(self.HINT_BRUSH)
        else:
            self.setBrush(self.NORMAL_BRUSH)
            self.setPen(self.NORMAL_PEN)
        parent = self.parentItem()
        if self.group and hasattr(parent, "highlight_group"):
            parent.highlight_group(self.group, False)
        scene = self.scene()
        if scene and scene.views():
            view = scene.views()[0]
            if view and view.window():
                view.window().statusBar().showMessage("Ready")
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            scene = self.scene()
            if scene.current_wire is None:
                scene.start_wire_drawing(self)
            else:
                scene.finish_wire_drawing(self)
            event.accept()
        else:
            super().mousePressEvent(event)


class WireItem(QGraphicsPathItem):
    COLORS = ["#E63946", "#1D3557", "#FFB703", "#52B788", "#0077B6", "#F8F9FA"]

    def __init__(self, start_pin: PinItem, color: QColor = None):
        super().__init__()
        self.start_pin = start_pin
        self.end_pin: PinItem | None = None
        self.color = color or QColor(self.COLORS[0])
        self.bend_points = []
        self.setPen(QPen(self.color, 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        self.setZValue(10)
        self.setFlags(QGraphicsItem.ItemIsSelectable)
        self.update_path()

    # --- geometry ---

    def shape(self):
        # Wider hit area for easy selection
        stroker = QPainterPathStroker()
        stroker.setWidth(12)
        return stroker.createStroke(self.path())

    def update_path(self, target: QPointF = None) -> None:
        p1 = self.start_pin.scenePos()
        p2 = self.end_pin.scenePos() if self.end_pin else (target or p1)

        points = build_orthogonal_points((p1.x(), p1.y()), (p2.x(), p2.y()), self.bend_points)
        path = QPainterPath()
        path.moveTo(QPointF(*points[0]))
        for point in points[1:]:
            path.lineTo(QPointF(*point))
        self.setPath(path)

    # --- painting ---

    def paint(self, painter, option, widget):
        if self.isSelected():
            # Glow outline when selected
            painter.setPen(QPen(QColor(255, 255, 255, 80), 9, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPath(self.path())
        painter.setPen(QPen(self.color, 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.drawPath(self.path())

    # --- interaction ---

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setSelected(True)
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        idx = 0
        for i, c in enumerate(self.COLORS):
            if QColor(c).name().upper() == self.color.name().upper():
                idx = i
                break
        self.color = QColor(self.COLORS[(idx + 1) % len(self.COLORS)])
        self.setPen(QPen(self.color, 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        self.update()
        event.accept()

    def remove_self(self) -> None:
        if self in getattr(self.start_pin, "connected_wires", []):
            self.start_pin.connected_wires.remove(self)
        if self.end_pin and self in getattr(self.end_pin, "connected_wires", []):
            self.end_pin.connected_wires.remove(self)
        scene = self.scene()
        if scene:
            scene.removeItem(self)
            views = scene.views()
            if views:
                window = views[0].window()
                if hasattr(window, 'push_history'):
                    window.push_history()
