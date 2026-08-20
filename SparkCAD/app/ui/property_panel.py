from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QLabel, QFormLayout,
                             QLineEdit, QSizePolicy, QSpacerItem)
from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt
from app.components.base import BaseComponent
from app.wire import WireItem


class PropertyPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(240)
        self.setStyleSheet("""
            background-color: #16161e;
            color: #ffffff;
            border-left: 1px solid #2b2b36;
        """)

        self.current_item = None
        self.form_widgets = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        self.title_label = QLabel("Properties")
        self.title_label.setStyleSheet("color: #52B788; font-weight: bold; font-size: 12px;")
        layout.addWidget(self.title_label)

        self.status_label = QLabel("Select a component or wire.")
        self.status_label.setStyleSheet("color: #cccccc; font-size: 10px;")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.form_layout = QFormLayout()
        self.form_layout.setLabelAlignment(Qt.AlignLeft)
        self.form_layout.setFormAlignment(Qt.AlignTop)
        self.form_layout.setSpacing(8)
        layout.addLayout(self.form_layout)

        layout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))

    def clear(self):
        while self.form_layout.count():
            item = self.form_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.form_widgets.clear()
        self.status_label.setText("Select a component or wire.")
        self.title_label.setText("Properties")
        self.current_item = None

    def _add_label(self, title, value):
        label = QLabel(str(value))
        label.setStyleSheet("color: #eeeeee; font-size: 11px;")
        self.form_layout.addRow(f"{title}:", label)
        self.form_widgets.append(label)

    def _add_editor(self, title, value, callback):
        editor = QLineEdit(str(value))
        editor.setStyleSheet("""
            QLineEdit {
                background: #1f1f29;
                color: #ffffff;
                border: 1px solid #2b2b36;
                border-radius: 4px;
                padding: 4px 6px;
            }
            QLineEdit:focus {
                border-color: #52B788;
            }
        """)
        editor.editingFinished.connect(lambda ed=editor: callback(ed.text()))
        self.form_layout.addRow(f"{title}:", editor)
        self.form_widgets.append(editor)

    def update_for_selection(self, items):
        self.clear()
        if not items:
            self.status_label.setText("Select a component or wire.")
            return

        if len(items) > 1:
            self.title_label.setText("Properties")
            self.status_label.setText(f"Multiple selection ({len(items)} items).")
            return

        item = items[0]
        self.current_item = item

        if isinstance(item, BaseComponent):
            self.title_label.setText("Component Properties")
            self.status_label.setText(f"{item.name} ({item.comp_type})")
            self._add_label("ID", item.id or "unsaved")
            self._add_editor("X", int(item.scenePos().x()), lambda text: self._update_position('x', text))
            self._add_editor("Y", int(item.scenePos().y()), lambda text: self._update_position('y', text))
            self._add_editor("Rotation", int(item.rotation()), lambda text: self._update_rotation(text))
            self._add_label("Pins", len(item.pins))
            pin_names = ", ".join(pin.name for pin in item.pins[:10])
            if len(item.pins) > 10:
                pin_names += ", ..."
            self._add_label("Pin List", pin_names)

            for key, value in item.get_properties().items():
                self._add_editor(key.replace('_', ' ').title(), value, lambda text, prop=key: self._update_component_property(prop, text))
        elif isinstance(item, WireItem):
            self.title_label.setText("Wire Properties")
            self.status_label.setText("Wire selected")
            self._add_editor("Color", item.color.name(), self._update_wire_color)
            if item.start_pin:
                self._add_label("Start Pin", f"{item.start_pin.parentItem().name} → {item.start_pin.name}")
            if item.end_pin:
                self._add_label("End Pin", f"{item.end_pin.parentItem().name} → {item.end_pin.name}")
        else:
            self.status_label.setText("Selected item has no editable properties.")

    def _update_position(self, axis, new_value):
        if not isinstance(self.current_item, BaseComponent):
            return
        try:
            value = float(new_value)
        except ValueError:
            return
        pos = self.current_item.pos()
        if axis == 'x':
            self.current_item.setPos(value, pos.y())
        else:
            self.current_item.setPos(pos.x(), value)
        self.current_item.update()

    def _update_rotation(self, new_value):
        if not isinstance(self.current_item, BaseComponent):
            return
        try:
            value = float(new_value)
        except ValueError:
            return
        self.current_item.setRotation(value)
        self.current_item.update()

    def _update_component_property(self, prop_name, new_value):
        if not isinstance(self.current_item, BaseComponent):
            return
        props = self.current_item.get_properties()
        if prop_name in props:
            props[prop_name] = new_value
            self.current_item.set_properties(props)
            self.current_item.update()

    def _update_wire_color(self, new_value):
        if not isinstance(self.current_item, WireItem):
            return
        try:
            from PyQt5.QtGui import QPen
            from PyQt5.QtCore import Qt
            new_color = QColor(new_value)
            self.current_item.color = new_color
            old_pen = self.current_item.pen()
            self.current_item.setPen(
                QPen(new_color, old_pen.widthF(), old_pen.style(),
                     old_pen.capStyle(), old_pen.joinStyle())
            )
            self.current_item.update()
        except Exception:
            pass
