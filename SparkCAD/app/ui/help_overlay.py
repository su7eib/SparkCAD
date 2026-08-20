from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt


class HelpOverlay(QWidget):
    _SHORTCUTS = [
        ("Drag from panel",    "Place component"),
        ("Click pin → pin",    "Connect wire"),
        ("Esc",                "Cancel wire"),
        ("Scroll wheel",       "Zoom in / out"),
        ("Middle drag / Shift+drag", "Pan canvas"),
        ("R",                  "Rotate selected"),
        ("Delete",             "Remove selected"),
        ("Double-click LED",   "Cycle LED color"),
        ("Double-click Resistor", "Cycle resistance"),
        ("Double-click wire",  "Cycle wire color"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setStyleSheet("""
            background-color: rgba(20, 20, 28, 210);
            border: 1px solid #3a3a50;
            border-radius: 8px;
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(3)

        title = QLabel("SparkCAD Shortcuts")
        title.setStyleSheet("color:#52B788; font-weight:bold; font-size:11px; "
                            "border-bottom:1px solid #3a3a50; padding-bottom:4px;")
        layout.addWidget(title)

        for key, desc in self._SHORTCUTS:
            lbl = QLabel(f"<b>{key}</b>: {desc}")
            lbl.setStyleSheet("color:#cccccc; font-size:9px;")
            layout.addWidget(lbl)
