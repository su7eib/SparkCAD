from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush
from app.components.base import BaseComponent


class BreadboardComponent(BaseComponent):
    def __init__(self):
        super().__init__("Breadboard", "breadboard")
        self.width, self.height = 388, 230

        # Power rails — top
        for c in range(1, 31):
            x = 20 + (c - 1) * 12
            self.add_pin(f"T+{c}", x, 20, "pwr_top_pos")
            self.add_pin(f"T-{c}", x, 32, "pwr_top_neg")

        # Main grid A-E (top half) — each column is internally connected
        for c in range(1, 31):
            x = 20 + (c - 1) * 12
            for row, y in zip("ABCDE", [55, 67, 79, 91, 103]):
                self.add_pin(f"{row}{c}", x, y, f"col_{c}_top")

        # Main grid F-J (bottom half)
        for c in range(1, 31):
            x = 20 + (c - 1) * 12
            for row, y in zip("FGHIJ", [132, 144, 156, 168, 180]):
                self.add_pin(f"{row}{c}", x, y, f"col_{c}_bot")

        # Power rails — bottom
        for c in range(1, 31):
            x = 20 + (c - 1) * 12
            self.add_pin(f"B-{c}", x, 203, "pwr_bot_neg")
            self.add_pin(f"B+{c}", x, 215, "pwr_bot_pos")

    def boundingRect(self):
        return QRectF(-5, -5, self.width + 10, self.height + 10)

    def highlight_group(self, group: str, on: bool) -> None:
        color = QColor("#52B788") if on else QColor("#222222")
        pen   = QPen(QColor("#74C69D"), 1) if on else QPen(QColor("#666666"), 1)
        for pin in self.pins:
            if pin.group == group:
                pin.setBrush(color)
                pin.setPen(pen)

    def paint_vector(self, p: QPainter):
        # Body
        p.setBrush(QBrush(QColor("#F5F5F5")))
        p.setPen(QPen(QColor("#D0D0D0"), 2))
        p.drawRoundedRect(0, 0, self.width, self.height, 6, 6)

        # Top rail lines
        p.setPen(QPen(QColor("#D32F2F"), 1.5))
        p.drawLine(18, 14, self.width - 18, 14)
        p.setPen(QPen(QColor("#1565C0"), 1.5))
        p.drawLine(18, 38, self.width - 18, 38)

        # Bottom rail lines
        p.setPen(QPen(QColor("#1565C0"), 1.5))
        p.drawLine(18, 197, self.width - 18, 197)
        p.setPen(QPen(QColor("#D32F2F"), 1.5))
        p.drawLine(18, 221, self.width - 18, 221)

        # Center channel gap
        p.setBrush(QBrush(QColor("#E8E8E8")))
        p.setPen(Qt.NoPen)
        p.drawRect(5, 112, self.width - 10, 8)

        # Column numbers
        p.setPen(QColor("#888888"))
        f = p.font(); f.setPointSize(5); p.setFont(f)
        for c in [1, 5, 10, 15, 20, 25, 30]:
            x = 20 + (c - 1) * 12
            p.drawText(x - 2, 48, str(c))
            p.drawText(x - 2, 128, str(c))

        # Row labels (left side)
        for i, r in enumerate("ABCDE"):
            p.drawText(8, 59 + i * 12, r)
        for i, r in enumerate("FGHIJ"):
            p.drawText(8, 136 + i * 12, r)
