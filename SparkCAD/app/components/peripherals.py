from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath
from app.components.base import BaseComponent

class PushButtonComponent(BaseComponent):
    def __init__(self):
        super().__init__("Push Button", "push_button")
        self.width, self.height = 50, 50
        self.add_pin("1", 10, 10)
        self.add_pin("2", 40, 10)
        self.add_pin("3", 10, 40)
        self.add_pin("4", 40, 40)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint_vector(self, p: QPainter):
        # Plastic body (dark grey/black)
        p.setBrush(QBrush(QColor("#252525")))
        p.setPen(QPen(QColor("#404040"), 1.5))
        p.drawRoundedRect(5, 5, 40, 40, 4, 4)

        # 4 metal corner pads
        p.setBrush(QBrush(QColor("#C8C8C8")))
        p.setPen(Qt.NoPen)
        p.drawRect(8, 8, 4, 4)
        p.drawRect(38, 8, 4, 4)
        p.drawRect(8, 38, 4, 4)
        p.drawRect(38, 38, 4, 4)

        # Circular button cap (black/colored)
        p.setBrush(QBrush(QColor("#D32F2F"))) # Red button cap
        p.setPen(QPen(QColor("#FF1744"), 1))
        p.drawEllipse(13, 13, 24, 24)
        
        # Center circle highlight
        p.setBrush(QBrush(QColor("#B71C1C")))
        p.drawEllipse(17, 17, 16, 16)


class BuzzerComponent(BaseComponent):
    def __init__(self):
        super().__init__("Passive Buzzer", "buzzer")
        self.width, self.height = 60, 60
        self.add_pin("+", 20, 55)
        self.add_pin("-", 40, 55)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint_vector(self, p: QPainter):
        # Metal leads
        p.setPen(QPen(QColor("#9E9E9E"), 2))
        p.drawLine(20, 30, 20, 55)
        p.drawLine(40, 30, 40, 55)

        # Circular body
        p.setBrush(QBrush(QColor("#1A1A1A")))
        p.setPen(QPen(QColor("#333333"), 1.5))
        p.drawEllipse(5, 5, 50, 50)

        # Top sound hole
        p.setBrush(QBrush(QColor("#000000")))
        p.setPen(Qt.NoPen)
        p.drawEllipse(22, 22, 16, 16)

        # Positive indicator (+)
        p.setPen(QPen(QColor("#FFFFFF"), 1.5))
        p.drawLine(15, 12, 15, 18)
        p.drawLine(12, 15, 18, 15)


class LDRComponent(BaseComponent):
    def __init__(self):
        super().__init__("Photoresistor (LDR)", "ldr")
        self.width, self.height = 40, 60
        self.add_pin("1", 13, 55)
        self.add_pin("2", 27, 55)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint_vector(self, p: QPainter):
        # Metal pins
        p.setPen(QPen(QColor("#9E9E9E"), 2))
        p.drawLine(13, 22, 13, 55)
        p.drawLine(27, 22, 27, 55)

        # Ceramic base (white/beige)
        p.setBrush(QBrush(QColor("#F5F5F5")))
        p.setPen(QPen(QColor("#E0E0E0"), 1.5))
        p.drawRoundedRect(5, 8, 30, 16, 3, 3)

        # Photo-sensitive CAD track (red/orange wave)
        p.setPen(QPen(QColor("#E65100"), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        path = QPainterPath()
        path.moveTo(8, 11)
        path.lineTo(15, 11)
        path.lineTo(15, 15)
        path.lineTo(25, 15)
        path.lineTo(25, 19)
        path.lineTo(32, 19)
        p.drawPath(path)
        
        # Transparent encapsulation coat
        p.setBrush(QBrush(QColor(255, 152, 0, 80)))
        p.setPen(Qt.NoPen)
        p.drawRect(7, 10, 26, 12)


class PIRSensorComponent(BaseComponent):
    def __init__(self):
        super().__init__("PIR Motion Sensor", "pir")
        self.width, self.height = 70, 70
        self.add_pin("VCC", 20, 65)
        self.add_pin("OUT", 35, 65)
        self.add_pin("GND", 50, 65)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint_vector(self, p: QPainter):
        # Main PCB board (green)
        p.setBrush(QBrush(QColor("#2E7D32")))
        p.setPen(QPen(QColor("#4CAF50"), 1.5))
        p.drawRoundedRect(5, 12, 60, 50, 4, 4)

        # Fresnel lens dome (white cylinder & dome)
        p.setBrush(QBrush(QColor("#EEEEEE")))
        p.setPen(QPen(QColor("#BDBDBD"), 1))
        p.drawEllipse(18, 18, 34, 34)
        
        # Draw lens grid segments
        p.setPen(QPen(QColor("#E0E0E0"), 1))
        p.drawLine(18, 35, 52, 35)
        p.drawLine(35, 18, 35, 52)
        p.drawEllipse(26, 26, 18, 18)

        # Three metal pins header
        p.setBrush(QBrush(QColor("#252525")))
        p.setPen(Qt.NoPen)
        p.drawRect(16, 56, 38, 6)

        # Labels
        p.setPen(QColor("#FFFFFF"))
        f = p.font(); f.setPointSize(4); p.setFont(f)
        p.drawText(15, 53, "VCC  OUT  GND")
