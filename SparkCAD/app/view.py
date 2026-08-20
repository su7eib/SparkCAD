from PyQt5.QtWidgets import QGraphicsView
from PyQt5.QtGui import QPainter, QCursor
from PyQt5.QtCore import Qt, QPoint, QPointF
from app.wire import WireItem
from app.components.base import BaseComponent
from app.components import create_component


class SparkCADView(QGraphicsView):
    def __init__(self, scene):
        super().__init__(scene)
        self.setRenderHint(QPainter.Antialiasing)
        self.setRenderHint(QPainter.SmoothPixmapTransform)
        self.setViewportUpdateMode(QGraphicsView.FullViewportUpdate)
        self.setDragMode(QGraphicsView.RubberBandDrag)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)
        self.setAcceptDrops(True)
        self.viewport().setAcceptDrops(True)

        self._zoom_factor = 1.15
        self._panning = False
        self._pan_x = 0
        self._pan_y = 0
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorViewCenter)

        # Connect scene signals → cursor + status bar updates
        scene.wiring_started.connect(self._on_wiring_started)
        scene.wiring_finished.connect(self._on_wiring_finished)

    # --- scene signal handlers ---

    def _on_wiring_started(self):
        self.viewport().setCursor(Qt.CrossCursor)

    def _on_wiring_finished(self):
        self.viewport().setCursor(Qt.ArrowCursor)

    # --- zoom ---

    def wheelEvent(self, event):
        if event.angleDelta().y() > 0:
            self.scale(self._zoom_factor, self._zoom_factor)
        else:
            self.scale(1 / self._zoom_factor, 1 / self._zoom_factor)
        event.accept()

    # --- pan ---

    def mousePressEvent(self, event):
        if event.button() == Qt.MiddleButton or (
            event.button() == Qt.LeftButton and event.modifiers() == Qt.ShiftModifier
        ):
            self._panning = True
            self._pan_x = event.x()
            self._pan_y = event.y()
            self.viewport().setCursor(Qt.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._panning:
            dx = event.x() - self._pan_x
            dy = event.y() - self._pan_y
            self._pan_x = event.x()
            self._pan_y = event.y()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - dx)
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - dy)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._panning:
            self._panning = False
            # Restore correct cursor
            if self.scene().current_wire:
                self.viewport().setCursor(Qt.CrossCursor)
            else:
                self.viewport().setCursor(Qt.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    # --- keyboard ---

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key_Escape:
            self.scene().cancel_wire_drawing()
        elif key == Qt.Key_R:
            for item in self.scene().selectedItems():
                if isinstance(item, BaseComponent):
                    item.setRotation(item.rotation() + 90)
                    for pin in item.pins:
                        pin.update_wires()
        elif key == Qt.Key_Delete:
            for item in list(self.scene().selectedItems()):
                if isinstance(item, WireItem):
                    item.remove_self()
                elif isinstance(item, BaseComponent):
                    for pin in item.pins:
                        for wire in list(pin.connected_wires):
                            wire.remove_self()
                    self.scene().removeItem(item)
        else:
            super().keyPressEvent(event)

    # --- drag & drop from library panel ---

    def dragEnterEvent(self, event):
        # Accept library drags that carry component type text.
        if event.mimeData().hasText() and event.mimeData().text().strip():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData().hasText() and event.mimeData().text().strip():
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        # Drop a component from the library onto the canvas, snapping to grid and centering under the cursor.
        comp_type = event.mimeData().text()
        comp = create_component(comp_type)
        if comp:
            self.scene().clearSelection()
            pos = self.mapToScene(event.pos())
            if self.scene().snap_to_grid:
                g = self.scene().grid_size
                pos.setX(round(pos.x() / g) * g)
                pos.setY(round(pos.y() / g) * g)
            comp.setPos(
                pos - QPointF(comp.boundingRect().width() / 2, comp.boundingRect().height() / 2)
            )
            self.scene().addItem(comp)
            comp.id = self.scene().assign_unique_id(comp)
            comp.start_drop_animation()
            comp.setSelected(True)
            comp.setZValue(1)
            event.setDropAction(Qt.CopyAction)
            event.accept()
        else:
            event.ignore()
