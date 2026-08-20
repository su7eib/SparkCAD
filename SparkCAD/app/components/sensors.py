from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush
from app.components.base import BaseComponent


class HCSR04Component(BaseComponent):
    def __init__(self):
        super().__init__("Ultrasonic HC-SR04", "hc_sr04")
        self.width, self.height = 105, 70
        self.add_pin("VCC",  30, 65)
        self.add_pin("TRIG", 43, 65)
        self.add_pin("ECHO", 56, 65)
        self.add_pin("GND",  69, 65)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint_vector(self, p: QPainter):
        # PCB
        p.setBrush(QBrush(QColor("#0D47A1")))
        p.setPen(QPen(QColor("#42A5F5"), 1.5))
        p.drawRoundedRect(5, 8, 95, 52, 4, 4)

        # Left transducer (T)
        p.setBrush(QBrush(QColor("#DCDCDC")))
        p.setPen(QPen(QColor("#9E9E9E"), 2))
        p.drawEllipse(10, 12, 34, 34)
        p.setBrush(QBrush(QColor("#2E2E2E")))
        p.setPen(Qt.NoPen)
        p.drawEllipse(14, 16, 26, 26)

        # Right transducer (R)
        p.setBrush(QBrush(QColor("#DCDCDC")))
        p.setPen(QPen(QColor("#9E9E9E"), 2))
        p.drawEllipse(61, 12, 34, 34)
        p.setBrush(QBrush(QColor("#2E2E2E")))
        p.setPen(Qt.NoPen)
        p.drawEllipse(65, 16, 26, 26)

        # Labels
        p.setPen(QColor("#FFFFFF"))
        f = p.font(); f.setPointSize(8); f.setBold(True); p.setFont(f)
        p.drawText(22, 33, "T")
        p.drawText(72, 33, "R")
        f.setPointSize(4); f.setBold(False); p.setFont(f)
        p.drawText(20, 59, "VCC  TRIG  ECHO  GND")


class DHT11Component(BaseComponent):
    def __init__(self):
        super().__init__("DHT11 Sensor", "dht11")
        self.width, self.height = 52, 72
        self.add_pin("VCC",  14, 67)
        self.add_pin("DATA", 26, 67)
        self.add_pin("GND",  38, 67)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint_vector(self, p: QPainter):
        # Body
        p.setBrush(QBrush(QColor("#1565C0")))
        p.setPen(QPen(QColor("#42A5F5"), 1))
        p.drawRoundedRect(5, 14, 42, 48, 3, 3)

        # Vent grid cover
        p.setBrush(QBrush(QColor("#0A2472")))
        p.setPen(Qt.NoPen)
        p.drawRect(9, 19, 34, 32)

        # Vent slots
        p.setBrush(QBrush(QColor("#1565C0")))
        for row in range(4):
            for col in range(3):
                p.drawRect(12 + col * 9, 22 + row * 7, 6, 4)

        # Text
        p.setPen(QColor("#FFFFFF"))
        f = p.font(); f.setPointSize(6); f.setBold(True); p.setFont(f)
        p.drawText(12, 12, "DHT11")
        f.setPointSize(4); f.setBold(False); p.setFont(f)
        p.drawText(8, 60, "VCC  DAT  GND")
