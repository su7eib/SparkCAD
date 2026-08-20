from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath
from app.components.base import BaseComponent


class LEDComponent(BaseComponent):
    COLORS = {
        "Red":    (QColor("#E63946"), QColor("#FF6B6B")),
        "Green":  (QColor("#52B788"), QColor("#74C69D")),
        "Blue":   (QColor("#0077B6"), QColor("#00B4D8")),
        "Yellow": (QColor("#FFB703"), QColor("#FFD166")),
        "Orange": (QColor("#FB8500"), QColor("#FFAA00")),
    }

    def __init__(self, color_name: str = "Red"):
        super().__init__(f"LED ({color_name})", "led")
        self.color_name = color_name
        self.width, self.height = 40, 60
        self.add_pin("Anode (+)",  15, 55)
        self.add_pin("Cathode (-)", 25, 55)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def get_properties(self):
        return {"color_name": self.color_name}

    def set_properties(self, props):
        self.color_name = props.get("color_name", "Red")
        self.name = f"LED ({self.color_name})"

    def mouseDoubleClickEvent(self, event):
        keys = list(self.COLORS.keys())
        idx = keys.index(self.color_name) if self.color_name in keys else 0
        self.color_name = keys[(idx + 1) % len(keys)]
        self.name = f"LED ({self.color_name})"
        self.update()
        event.accept()

    def paint(self, painter, option, widget):
        # Always use vector for LED (color-specific rendering)
        self.paint_vector(painter)

    def paint_vector(self, p: QPainter):
        base, bright = self.COLORS.get(self.color_name, self.COLORS["Red"])

        # Leads
        p.setPen(QPen(QColor("#9E9E9E"), 2))
        p.drawLine(15, 26, 15, 55)
        p.drawLine(25, 26, 25, 55)

        # Dome body
        p.setBrush(QBrush(base))
        p.setPen(QPen(bright, 1))
        path = QPainterPath()
        path.moveTo(10, 26)
        path.lineTo(10, 16)
        path.arcTo(10, 5, 20, 20, 180, -180)
        path.lineTo(30, 26)
        path.closeSubpath()
        p.drawPath(path)

        # Flat rim
        p.drawRoundedRect(8, 24, 24, 3, 1, 1)

        # Glare highlight
        p.setBrush(QBrush(QColor(255, 255, 255, 140)))
        p.setPen(Qt.NoPen)
        p.drawEllipse(13, 10, 4, 8)


class ResistorComponent(BaseComponent):
    _BANDS = {
        "220":  ["#CC0000","#CC0000","#8B4513","#D4AF37"],
        "1k":   ["#8B4513","#000000","#CC0000","#D4AF37"],
        "10k":  ["#8B4513","#000000","#FF6600","#D4AF37"],
        "100k": ["#8B4513","#000000","#FFD700","#D4AF37"],
    }
    _VALUES = ["220", "1k", "10k", "100k"]

    def __init__(self, value_str: str = "1k"):
        super().__init__(f"Resistor ({value_str}\u03a9)", "resistor")
        self.value_str = value_str
        self.width, self.height = 80, 30
        self.add_pin("1", 5,  15)
        self.add_pin("2", 75, 15)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def get_properties(self):
        return {"value_str": self.value_str}

    def set_properties(self, props):
        self.value_str = props.get("value_str", "1k")
        self.name = f"Resistor ({self.value_str}\u03a9)"

    def mouseDoubleClickEvent(self, event):
        idx = self._VALUES.index(self.value_str) if self.value_str in self._VALUES else 0
        self.value_str = self._VALUES[(idx + 1) % len(self._VALUES)]
        self.name = f"Resistor ({self.value_str}\u03a9)"
        self.update()
        event.accept()

    def paint_vector(self, p: QPainter):
        # Lead wire
        p.setPen(QPen(QColor("#9E9E9E"), 2))
        p.drawLine(5, 15, 75, 15)

        # Body
        p.setBrush(QBrush(QColor("#E8C97A")))
        p.setPen(QPen(QColor("#B8904A"), 1))
        p.drawRoundedRect(20, 8, 40, 14, 3, 3)

        # Color bands
        bands = self._BANDS.get(self.value_str, self._BANDS["1k"])
        positions = [26, 33, 40, 47]
        p.setPen(Qt.NoPen)
        for x, color in zip(positions, bands):
            p.setBrush(QBrush(QColor(color)))
            p.drawRect(x, 8, 4, 14)

        # Overlay value
        p.setPen(QColor("#1a1a1a"))
        f = p.font(); f.setPointSize(6); f.setBold(True); p.setFont(f)
        p.drawText(24, 21, self.value_str)


class PotentiometerComponent(BaseComponent):
    def __init__(self):
        super().__init__("Potentiometer", "potentiometer")
        self.width, self.height = 50, 70
        self.add_pin("GND",    10, 65)
        self.add_pin("Signal", 25, 65)
        self.add_pin("VCC",    40, 65)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint_vector(self, p: QPainter):
        # Leads
        p.setPen(QPen(QColor("#9E9E9E"), 2))
        for x in [10, 25, 40]:
            p.drawLine(x, 30, x, 65)

        # Outer casing
        p.setBrush(QBrush(QColor("#1565C0")))
        p.setPen(QPen(QColor("#1976D2"), 1))
        p.drawEllipse(4, 4, 42, 42)

        # Knob
        p.setBrush(QBrush(QColor("#E0E0E0")))
        p.setPen(QPen(QColor("#BDBDBD"), 1))
        p.drawEllipse(11, 11, 28, 28)

        # Pointer line
        p.setPen(QPen(QColor("#333333"), 2))
        p.drawLine(25, 25, 25, 13)
