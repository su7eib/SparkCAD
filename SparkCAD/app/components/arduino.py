from PyQt5.QtCore import QRectF, Qt
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QFont
from app.components.base import BaseComponent


class ArduinoUnoComponent(BaseComponent):
    def __init__(self):
        super().__init__("Arduino Uno R3", "arduino_uno")
        self.width, self.height = 240, 170

        for name, x in [("SCL",40),("SDA",50),("AREF",60),("GND",70),
                         ("D13",80),("D12",90),("D11",100),("D10",110),("D9",120),("D8",130),
                         ("D7",150),("D6",160),("D5",170),("D4",180),
                         ("D3",190),("D2",200),("TX",210),("RX",220)]:
            self.add_pin(name, x, 12)

        for name, x in [("IOREF",50),("RESET",60),("3.3V",70),("5V",80),
                         ("GND1",90),("GND2",100),("VIN",110),
                         ("A0",130),("A1",140),("A2",150),("A3",160),("A4",170),("A5",180)]:
            self.add_pin(name, x, 158)

    def boundingRect(self):
        return QRectF(-10, -5, self.width + 20, self.height + 10)

    def paint_vector(self, p: QPainter):
        # PCB body
        p.setBrush(QBrush(QColor("#005F73")))
        p.setPen(QPen(QColor("#0A9396"), 2))
        p.drawRoundedRect(0, 0, self.width, self.height, 8, 8)

        # USB connector
        p.setBrush(QBrush(QColor("#C8C8C8")))
        p.setPen(QPen(QColor("#999999"), 1))
        p.drawRoundedRect(-8, 24, 44, 36, 3, 3)
        p.setBrush(QBrush(QColor("#505050")))
        p.drawRect(-4, 31, 10, 22)

        # DC barrel jack
        p.setBrush(QBrush(QColor("#1A1A1A")))
        p.setPen(QPen(QColor("#333333"), 1))
        p.drawRoundedRect(-6, 100, 50, 42, 2, 2)
        p.setBrush(QBrush(QColor("#0D0D0D")))
        p.drawEllipse(10, 112, 16, 16)

        # ATmega MCU chip
        p.setBrush(QBrush(QColor("#252525")))
        p.setPen(QPen(QColor("#404040"), 1))
        p.drawRect(95, 63, 92, 30)
        p.setBrush(QBrush(QColor("#BEBEBE")))
        for i in range(14):
            px = 100 + i * 6
            p.drawRect(px, 59, 3, 4)
            p.drawRect(px, 93, 3, 4)

        # Pin headers
        p.setBrush(QBrush(QColor("#1F1F1F")))
        p.setPen(QPen(QColor("#000000"), 1))
        p.drawRect(35, 8, 195, 8)
        p.drawRect(45, 154, 145, 8)

        # Labels
        p.setPen(QColor("#FFFFFF"))
        f = p.font(); f.setPointSize(7); f.setBold(True); p.setFont(f)
        p.drawText(88, 28, "SparkCAD  UNO R3")
        f.setPointSize(4); f.setBold(False); p.setFont(f)
        p.drawText(33, 22, "SCL SDA AREF GND 13  12  11  10   9   8")
        p.drawText(148, 22, " 7   6   5   4   3   2  TX  RX")
        p.drawText(43, 149, "IOREF  RST  3V3  5V  GND GND VIN  A0  A1  A2  A3  A4  A5")


class ArduinoNanoComponent(BaseComponent):
    def __init__(self):
        super().__init__("Arduino Nano", "arduino_nano")
        self.width, self.height = 70, 170

        for i, name in enumerate(["D13","3V3","REF","A0","A1","A2","A3","A4","A5","A6","A7","5V","RST","GND","VIN"]):
            self.add_pin(name, 10, 20 + i * 10)
        for i, name in enumerate(["D12","D11","D10","D9","D8","D7","D6","D5","D4","D3","D2","GND","RST","RX","TX"]):
            self.add_pin(name, 60, 20 + i * 10)

    def boundingRect(self):
        return QRectF(-5, -5, self.width + 10, self.height + 10)

    def paint_vector(self, p: QPainter):
        p.setBrush(QBrush(QColor("#005F73")))
        p.setPen(QPen(QColor("#0A9396"), 1.5))
        p.drawRoundedRect(0, 0, self.width, self.height, 4, 4)

        # Mini-USB
        p.setBrush(QBrush(QColor("#C8C8C8")))
        p.setPen(QPen(QColor("#999999"), 1))
        p.drawRect(20, -5, 30, 12)

        # MCU chip
        p.setBrush(QBrush(QColor("#252525")))
        p.setPen(QPen(QColor("#404040"), 1))
        p.drawRect(22, 72, 26, 26)

        # Header sockets
        p.setBrush(QBrush(QColor("#1F1F1F")))
        p.setPen(Qt.NoPen)
        p.drawRect(6, 15, 8, 150)
        p.drawRect(56, 15, 8, 150)

        p.setPen(QColor("#FFFFFF"))
        f = p.font(); f.setPointSize(5); p.setFont(f)
        p.drawText(23, 112, "NANO")
        for i, n in enumerate(["13","3V3","REF","A0","A1","A2","A3","A4","A5","A6","A7","5V","RST","GND","VIN"]):
            p.drawText(16, 24 + i * 10, n)
        for i, n in enumerate(["12","11","10","9","8","7","6","5","4","3","2","GND","RST","RX","TX"]):
            p.drawText(42, 24 + i * 10, n)


class ArduinoMegaComponent(BaseComponent):
    def __init__(self):
        super().__init__("Arduino Mega 2560", "arduino_mega")
        self.width, self.height = 340, 170

        for name, x in [("SCL",40),("SDA",50),("AREF",60),("GND",70),
                         ("D13",80),("D12",90),("D11",100),("D10",110),("D9",120),("D8",130),
                         ("D7",150),("D6",160),("D5",170),("D4",180),
                         ("D3",190),("D2",200),("TX0",210),("RX0",220)]:
            self.add_pin(name, x, 12)

        for name, x in [("IOREF",50),("RESET",60),("3.3V",70),("5V",80),
                         ("GND1",90),("GND2",100),("VIN",110)]:
            self.add_pin(name, x, 158)

        for i, n in enumerate([f"A{j}" for j in range(16)]):
            self.add_pin(n, 130 + i * 10, 158)

        # Extra digital headers D22-D53
        for idx in range(16):
            self.add_pin(f"D{22+idx*2}",   310, 30 + idx * 8)
            self.add_pin(f"D{23+idx*2}", 322, 30 + idx * 8)
        self.add_pin("5V", 310, 160)
        self.add_pin("GND", 322, 160)

    def boundingRect(self):
        return QRectF(-10, -5, self.width + 20, self.height + 10)

    def paint_vector(self, p: QPainter):
        p.setBrush(QBrush(QColor("#005F73")))
        p.setPen(QPen(QColor("#0A9396"), 2))
        p.drawRoundedRect(0, 0, self.width, self.height, 8, 8)

        # USB
        p.setBrush(QBrush(QColor("#C8C8C8")))
        p.setPen(QPen(QColor("#999999"), 1))
        p.drawRoundedRect(-8, 24, 44, 36, 3, 3)
        p.setBrush(QBrush(QColor("#505050")))
        p.drawRect(-4, 31, 10, 22)

        # DC jack
        p.setBrush(QBrush(QColor("#1A1A1A")))
        p.setPen(QPen(QColor("#333333"), 1))
        p.drawRoundedRect(-6, 100, 50, 42, 2, 2)

        # MCU
        p.setBrush(QBrush(QColor("#252525")))
        p.setPen(QPen(QColor("#404040"), 1))
        p.drawRect(240, 68, 38, 38)

        # Right header block
        p.setBrush(QBrush(QColor("#1F1F1F")))
        p.setPen(Qt.NoPen)
        p.drawRect(305, 24, 22, 142)

        # Labels
        p.setPen(QColor("#FFFFFF"))
        f = p.font(); f.setPointSize(6); f.setBold(True); p.setFont(f)
        p.drawText(85, 28, "SparkCAD  MEGA 2560")
        f.setPointSize(4); f.setBold(False); p.setFont(f)
        p.drawText(300, 20, "D22-D53")


class ESP32Component(BaseComponent):
    def __init__(self):
        super().__init__("ESP32 DevKit V1", "esp32")
        self.width, self.height = 90, 180

        left_pins = ["EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25", "D26", "D27", "D14", "D12", "D13", "GND", "VIN"]
        right_pins = ["D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5", "D17", "D16", "D4", "D2", "D15", "GND", "3V3"]

        for i, name in enumerate(left_pins):
            self.add_pin(name, 10, 25 + i * 10)
        for i, name in enumerate(right_pins):
            self.add_pin(name, 80, 25 + i * 10)

    def boundingRect(self):
        return QRectF(-5, -5, self.width + 10, self.height + 10)

    def paint_vector(self, p: QPainter):
        # PCB board (black/dark grey)
        p.setBrush(QBrush(QColor("#1A1A1A")))
        p.setPen(QPen(QColor("#D4AF37"), 1.5))
        p.drawRoundedRect(0, 0, self.width, self.height, 6, 6)

        # Micro-USB port
        p.setBrush(QBrush(QColor("#C8C8C8")))
        p.setPen(QPen(QColor("#999999"), 1))
        p.drawRect(30, -4, 30, 10)

        # Onboard buttons (EN / BOOT)
        p.setBrush(QBrush(QColor("#404040")))
        p.setPen(QPen(QColor("#777777"), 1))
        p.drawRect(12, 10, 12, 10) # EN Button
        p.drawRect(66, 10, 12, 10) # BOOT Button
        p.setBrush(QBrush(QColor("#BEBEBE")))
        p.drawEllipse(15, 12, 6, 6)
        p.drawEllipse(69, 12, 6, 6)

        # ESP32-WROOM-32 Module Metal Shield
        p.setBrush(QBrush(QColor("#D0D0D0")))
        p.setPen(QPen(QColor("#A0A0A0"), 1))
        p.drawRoundedRect(22, 35, 46, 52, 2, 2)
        # Antenna black area on top of shield
        p.setBrush(QBrush(QColor("#000000")))
        p.setPen(Qt.NoPen)
        p.drawRect(24, 37, 42, 12)

        # Draw chip details
        p.setPen(QColor("#555555"))
        f = p.font(); f.setPointSize(4); p.setFont(f)
        p.drawText(26, 65, "ESP-WROOM-32")
        p.drawText(26, 75, "FCC ID:2AC7Z")

        # Pins header strips
        p.setBrush(QBrush(QColor("#252525")))
        p.setPen(Qt.NoPen)
        p.drawRect(6, 20, 8, 150)
        p.drawRect(76, 20, 8, 150)

        # White labels text
        p.setPen(QColor("#FFFFFF"))
        f.setPointSize(4); p.setFont(f)
        left_labels = ["EN", "VP", "VN", "34", "35", "32", "33", "25", "26", "27", "14", "12", "13", "GND", "VIN"]
        right_labels = ["23", "22", "TX", "RX", "21", "19", "18", "5", "17", "16", "4", "2", "15", "GND", "3V3"]
        
        for i, lbl in enumerate(left_labels):
            p.drawText(16, 28 + i * 10, lbl)
        for i, lbl in enumerate(right_labels):
            p.drawText(62, 28 + i * 10, lbl)

        # Title
        f.setPointSize(5); f.setBold(True); p.setFont(f)
        p.drawText(25, 115, "ESP32 DEVKIT")

