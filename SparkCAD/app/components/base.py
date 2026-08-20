from PyQt5.QtWidgets import QGraphicsObject, QGraphicsItem
from PyQt5.QtCore import QRectF, QPointF, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt5.QtGui import QPainter, QColor
from PyQt5.QtCore import Qt


class BaseComponent(QGraphicsObject):
    def __init__(self, name: str, comp_type: str):
        super().__init__()
        self.name = name
        self.comp_type = comp_type
        self.id = ""
        self.width = 100
        self.height = 60
        self.pins: list = []
        self._anim_scale = 1.0

        self.setFlags(
            QGraphicsItem.ItemIsMovable |
            QGraphicsItem.ItemIsSelectable |
            QGraphicsItem.ItemSendsGeometryChanges
        )

    # --- pyqtProperty for smooth scale animation ---

    def _get_anim_scale(self) -> float:
        return self._anim_scale

    def _set_anim_scale(self, value: float) -> None:
        self._anim_scale = value
        self.setScale(value)

    animScale = pyqtProperty(float, _get_anim_scale, _set_anim_scale)

    # --- pin management ---

    def add_pin(self, name: str, x: float, y: float, group: str = None):
        from app.wire import PinItem
        pin = PinItem(name, x, y, group, self)
        self.pins.append(pin)
        return pin

    # --- animations ---

    def start_drop_animation(self) -> None:
        self.setScale(0.05)
        self._drop_anim = QPropertyAnimation(self, b"animScale")
        self._drop_anim.setDuration(380)
        self._drop_anim.setStartValue(0.05)
        self._drop_anim.setEndValue(1.0)
        self._drop_anim.setEasingCurve(QEasingCurve.OutBack)
        self._drop_anim.start(QPropertyAnimation.DeleteWhenStopped)

    # --- grid snap & wire update ---

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemPositionChange and self.scene():
            scene = self.scene()
            if getattr(scene, "snap_to_grid", False):
                g = scene.grid_size
                return QPointF(round(value.x() / g) * g, round(value.y() / g) * g)
        if change in (QGraphicsItem.ItemPositionHasChanged, QGraphicsItem.ItemTransformHasChanged):
            for pin in self.pins:
                pin.update_wires()
            scene = self.scene()
            if scene and hasattr(scene, 'schedule_history_push'):
                scene.schedule_history_push()
        return super().itemChange(change, value)

    # --- serialization hooks (override in subclasses) ---

    def get_properties(self) -> dict:
        return {}

    def set_properties(self, props: dict) -> None:
        pass

    # --- drawing ---

    def boundingRect(self) -> QRectF:
        return QRectF(0, 0, self.width, self.height)

    def paint(self, painter: QPainter, option, widget):
        self.paint_vector(painter)

    def paint_vector(self, painter: QPainter) -> None:
        """Override in subclasses to provide a vector drawing fallback."""
        pass
