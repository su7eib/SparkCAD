from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush
from app.components.base import BaseComponent


class ServoComponent(BaseComponent):
    def __init__(self):
        super().__init__("Servo SG90", "servo")
        self.width, self.height = 92, 82
        self.add_pin("GND (Brown)", 28, 77)
        self.add_pin("VCC (Red)",   40, 77)
        self.add_pin("PWM (Orange)", 52, 77)

    def boundingRect(self):
        return QRectF(0, 0, self.width, self.height)

    def paint_vector(self, p: QPainter):
        # Wire bundle
        p.setPen(QPen(QColor("#5D3A1A"), 2.5)); p.drawLine(28, 46, 28, 77)
        p.setPen(QPen(QColor("#D32F2F"), 2.5)); p.drawLine(40, 46, 40, 77)
        p.setPen(QPen(QColor("#E65100"), 2.5)); p.drawLine(52, 46, 52, 77)

        # Main casing
        p.setBrush(QBrush(QColor("#1565C0")))
        p.setPen(QPen(QColor("#42A5F5"), 1.5))
        p.drawRoundedRect(10, 16, 72, 32, 5, 5)

        # Mounting ears
        p.setBrush(QBrush(QColor("#0D47A1")))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(0,  22, 12, 14, 2, 2)
        p.drawRoundedRect(80, 22, 12, 14, 2, 2)

        # Output shaft hub
        p.setBrush(QBrush(QColor("#EEEEEE")))
        p.setPen(QPen(QColor("#BDBDBD"), 1))
        p.drawEllipse(20, 7, 18, 18)

        # Servo arm
        p.setBrush(QBrush(QColor("#F5F5F5")))
        p.setPen(QPen(QColor("#CCCCCC"), 1))
        p.drawRoundedRect(14, 12, 52, 7, 3, 3)
        p.drawEllipse(23, 9, 12, 12)

        # Brand label
        p.setPen(QColor("#FFFFFF"))
        f = p.font(); f.setPointSize(6); f.setBold(True); p.setFont(f)
        p.drawText(28, 34, "SG90")
