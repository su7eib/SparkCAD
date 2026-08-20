from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QListWidget, QListWidgetItem, QPushButton, QSizePolicy,
                              QApplication, QLineEdit)
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QColor
from PyQt5.QtCore import Qt, QSize, QPoint, QPropertyAnimation, QParallelAnimationGroup, QEasingCurve, QMimeData
from PyQt5.QtGui import QDrag
from app.components import create_component, COMPONENT_REGISTRY
import os


def filter_component_items(items, query: str):
    if not query:
        return list(items)
    needle = query.strip().lower()
    results = []
    for item in items:
        if len(item) == 3:
            category, display_name, comp_type = item
        else:
            category, display_name = None, item[0]
            comp_type = item[1] if len(item) > 1 else ""
        if any(needle in value.lower() for value in (category or "", display_name, comp_type)):
            results.append(item)
    return results


class LibraryListWidget(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setViewMode(QListWidget.IconMode)
        self.setMovement(QListWidget.Static)
        self.setSpacing(8)
        self.setResizeMode(QListWidget.Adjust)
        self.setIconSize(QSize(64, 64))
        self.setDragEnabled(True)
        self.setAcceptDrops(False)
        self.setDragDropMode(QListWidget.DragOnly)
        self.setDefaultDropAction(Qt.CopyAction)
        self.setSelectionMode(QListWidget.SingleSelection)

    def set_items(self, items):
        self.clear()
        current_category = None
        for category, display_name, comp_type in items:
            if category != current_category:
                header = QListWidgetItem(category)
                header.setFlags(Qt.NoItemFlags)
                header.setTextAlignment(Qt.AlignCenter)
                header.setBackground(QColor("#252535"))
                header.setForeground(QColor("#74C69D"))
                self.addItem(header)
                current_category = category
            item = QListWidgetItem(_make_icon(comp_type), display_name)
            item.setData(Qt.UserRole, comp_type)
            item.setTextAlignment(Qt.AlignCenter)
            item.setFlags(item.flags() | Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.addItem(item)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            item = self.itemAt(event.pos())
            if item and item.data(Qt.UserRole):
                self.setCurrentItem(item)
        super().mousePressEvent(event)

    def startDrag(self, supported_actions):
        item = self.currentItem()
        if not item:
            return
        comp_type = item.data(Qt.UserRole)
        if not comp_type:
            return
        drag = QDrag(self)
        mime = QMimeData()
        mime.setText(comp_type)
        drag.setMimeData(mime)
        icon_pix = item.icon().pixmap(QSize(64, 64))
        if not icon_pix.isNull():
            drag.setPixmap(icon_pix)
            drag.setHotSpot(QPoint(icon_pix.width() // 2, icon_pix.height() // 2))
        drag.exec_(Qt.CopyAction if supported_actions == 0 else supported_actions)


def _make_icon(comp_type: str) -> QIcon:
    """Render component vector into a 72x72 icon.

    The app no longer relies on raster images for components.
    Instead, each built-in component is rendered with vector art.
    """
    canvas = QPixmap(80, 80)
    canvas.fill(Qt.transparent)
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.Antialiasing)
    comp = create_component(comp_type)
    if comp:
        rect = comp.boundingRect()
        scale = min(64 / max(rect.width(), 1), 64 / max(rect.height(), 1))
        painter.translate(40, 40)
        painter.scale(scale, scale)
        painter.translate(-rect.center().x(), -rect.center().y())
        comp.paint_vector(painter)
    else:
        painter.fillRect(10, 10, 60, 60, QColor("#fff8d1"))
        painter.setPen(QColor("#d49a0b"))
        painter.drawRoundedRect(10, 10, 60, 60, 12, 12)
        font = painter.font()
        font.setPointSize(8)
        painter.setFont(font)
        painter.drawText(canvas.rect(), Qt.AlignCenter, comp_type.replace("_", " ").title())
    painter.end()
    return QIcon(canvas)


class CollapsibleLibraryPanel(QWidget):
    _EXPANDED = 230
    _COLLAPSED = 26

    def __init__(self, parent=None):
        super().__init__(parent)
        self._expanded = True

        # --- outer layout ---
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # --- content area ---
        self.content = QWidget()
        self.content.setStyleSheet("background:#16161e; border-right:1px solid #2b2b36;")
        inner = QVBoxLayout(self.content)
        inner.setContentsMargins(6, 8, 6, 6)
        inner.setSpacing(6)

        title = QLabel("COMPONENTS")
        title.setStyleSheet("color:#52B788; font-weight:bold; font-size:10px; letter-spacing:1px;")
        inner.addWidget(title)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search components")
        self.search_box.setClearButtonEnabled(True)
        self.search_box.setStyleSheet("""
            QLineEdit {
                background:#212130; color:#ffffff; border:1px solid #2b2b36; border-radius:6px;
                padding:4px 6px; font-size:10px;
            }
        """)
        self.search_box.textChanged.connect(self._filter_library)
        inner.addWidget(self.search_box)

        self.library = LibraryListWidget()
        self.library.setStyleSheet("""
            QListWidget { background:#16161e; border:none; }
            QListWidget::item {
                background:#212130; border-radius:6px;
                color:#dddddd; font-size:9px;
                padding:4px; margin:3px;
            }
            QListWidget::item:hover  { background:#2e2e42; border:1px solid #52B788; }
            QListWidget::item:selected { background:#2e2e42; border:1px solid #74C69D; }
        """)
        inner.addWidget(self.library)
        outer.addWidget(self.content)

        # --- toggle button ---
        self.toggle_btn = QPushButton("◀")
        self.toggle_btn.setFixedWidth(self._COLLAPSED)
        self.toggle_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        self.toggle_btn.setStyleSheet("""
            QPushButton { background:#212130; color:#aaaaaa; border:none; font-size:13px; }
            QPushButton:hover { background:#52B788; color:#ffffff; }
        """)
        self.toggle_btn.clicked.connect(self._toggle)
        outer.addWidget(self.toggle_btn)

        self.setFixedWidth(self._EXPANDED)
        self._all_items = list(COMPONENT_REGISTRY)
        self._populate()

    def _populate(self) -> None:
        self.library.set_items(self._all_items)

    def _filter_library(self, query: str) -> None:
        self.library.set_items(filter_component_items(self._all_items, query))

    def refresh_icons(self) -> None:
        # Only regenerate icons for items that are missing their icon,
        # avoiding the heavy re-render every second from the periodic update timer.
        for i in range(self.library.count()):
            item = self.library.item(i)
            comp_type = item.data(Qt.UserRole)
            if comp_type and item.icon().isNull():
                item.setIcon(_make_icon(comp_type))


    def _toggle(self) -> None:
        target = self._COLLAPSED if self._expanded else self._EXPANDED
        start  = self._EXPANDED  if self._expanded else self._COLLAPSED

        group = QParallelAnimationGroup(self)
        for prop in [b"minimumWidth", b"maximumWidth"]:
            anim = QPropertyAnimation(self, prop)
            anim.setDuration(280)
            anim.setEasingCurve(QEasingCurve.InOutCubic)
            anim.setStartValue(start)
            anim.setEndValue(target)
            group.addAnimation(anim)

        if self._expanded:
            group.finished.connect(lambda: self.content.hide())
            self.toggle_btn.setText("▶")
        else:
            self.content.show()
            self.toggle_btn.setText("◀")

        self._expanded = not self._expanded
        self._panel_anim = group   # keep reference to prevent GC
        group.start()
