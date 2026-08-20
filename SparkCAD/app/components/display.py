from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QFont
from app.components.base import BaseComponent


class LCD1602Component(BaseComponent):
    def __init__(self):
        super().__init__("LCD 16x2 I2C", "lcd1602")
        self.width, self.height = 192, 92
        self.add_pin("GND", 142, 84)
        self.add_pin("VCC", 154, 84)
        self.add_pin("SDA", 166, 84)
        self.add_pin("SCL", 178, 84)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint_vector(self, p: QPainter):
        # PCB
        p.setBrush(QBrush(QColor("#1B5E20")))
        p.setPen(QPen(QColor("#388E3C"), 1.5))
        p.drawRoundedRect(4, 4, 184, 84, 5, 5)

        # Display bezel
        p.setBrush(QBrush(QColor("#0D0D0D")))
        p.setPen(QPen(QColor("#2A2A2A"), 1))
        p.drawRoundedRect(14, 12, 152, 52, 3, 3)

        # LCD screen area
        p.setBrush(QBrush(QColor("#6FAB62")))
        p.setPen(Qt.NoPen)
        p.drawRect(20, 17, 140, 42)

        # Screen text
        p.setPen(QColor("#0D2B04"))
        f = QFont("Courier"); f.setPointSize(8); f.setBold(True); p.setFont(f)
        p.drawText(25, 33, "SparkCAD LCD")
        p.drawText(25, 50, "16x2  I2C 0x27")

        # I2C backpack chip
        p.setBrush(QBrush(QColor("#021B58")))
        p.setPen(QPen(QColor("#0D47A1"), 1))
        p.drawRect(136, 70, 42, 12)

        p.setPen(QColor("#FFFFFF"))
        f2 = p.font(); f2.setPointSize(4); p.setFont(f2)
        p.drawText(137, 67, "GND  VCC  SDA  SCL")
