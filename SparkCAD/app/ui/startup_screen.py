import os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QFrame, QListWidget, QListWidgetItem,
                             QSpacerItem, QSizePolicy)
from PyQt5.QtGui import QPixmap, QColor, QFont, QIcon
from PyQt5.QtCore import Qt, QPointF, QSize

class StartupScreen(QWidget):
    def __init__(self, parent=None, recent_projects=None, on_start=None, on_open_project=None):
        super().__init__(parent)
        self.on_start = on_start
        self.on_open_project = on_open_project
        self.recent_projects = recent_projects or []
        self.setAttribute(Qt.WA_StyledBackground, True)
        
        # Main layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(30)
        
        # Left Panel (Recent Projects & Info)
        self.left_panel = QFrame()
        self.left_panel.setFrameShape(QFrame.StyledPanel)
        left_layout = QVBoxLayout(self.left_panel)
        left_layout.setContentsMargins(24, 24, 24, 24)
        left_layout.setSpacing(16)
        
        recent_title = QLabel("📂 Recent Projects / المشاريع الأخيرة")
        recent_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #4F46E5;")
        left_layout.addWidget(recent_title)
        
        self.recent_list = QListWidget()
        self.recent_list.setIconSize(QSize(24, 24))
        self.recent_list.itemActivated.connect(self._open_recent_project)
        left_layout.addWidget(self.recent_list)
        
        # Info Card
        self.info_card = QFrame()
        info_layout = QVBoxLayout(self.info_card)
        info_layout.setContentsMargins(16, 16, 16, 16)
        
        info_title = QLabel("💡 Tip / نصيحة")
        info_title.setStyleSheet("font-weight: bold; font-size: 12px; color: #10B981;")
        info_layout.addWidget(info_title)
        
        info_text = QLabel(
            "SparkCAD renders electronics directly with vector art. Drag elements from the left panel onto the workspace, and connect pins using wire tools."
        )
        info_text.setWordWrap(True)
        info_text.setStyleSheet("font-size: 11px; line-height: 1.4;")
        info_layout.addWidget(info_text)
        left_layout.addWidget(self.info_card)
        
        main_layout.addWidget(self.left_panel, stretch=2)
        
        # Right Panel (Hero Area)
        right_panel = QFrame()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(24)
        right_layout.setAlignment(Qt.AlignCenter)
        
        # Glowing Logo Card
        self.logo_card = QFrame()
        self.logo_card.setFixedSize(180, 180)
        logo_card_layout = QVBoxLayout(self.logo_card)
        logo_card_layout.setContentsMargins(10, 10, 10, 10)
        logo_card_layout.setAlignment(Qt.AlignCenter)
        
        logo = QLabel()
        logo.setFixedSize(150, 150)
        logo.setAlignment(Qt.AlignCenter)
        icon_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "images", "Logo.png")
        if os.path.exists(icon_path):
            pix = QPixmap(icon_path).scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo.setPixmap(pix)
        else:
            logo.setText("⚡")
            logo.setStyleSheet("font-size: 72px; color: #F59E0B;")
        logo_card_layout.addWidget(logo)
        right_layout.addWidget(self.logo_card)
        
        # App Title & Subtitle
        title = QLabel("SparkCAD")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 48px; font-weight: 900; color: #4F46E5; letter-spacing: 1px;")
        right_layout.addWidget(title)
        
        subtitle = QLabel("Electronics Design & Wiring Simulator\nمحاكي تصميم الدوائر وتوصيل الأسلاك")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("font-size: 14px; color: #6B7280; font-weight: 500; line-height: 1.5;")
        right_layout.addWidget(subtitle)
        
        # Action Buttons
        self.start_button = QPushButton("🚀 Open Workspace / فتح مساحة العمل")
        self.start_button.setFixedHeight(48)
        self.start_button.setCursor(Qt.PointingHandCursor)
        self.start_button.clicked.connect(self._start)
        right_layout.addWidget(self.start_button)
        
        # Link / Credit
        link = QLabel('<a href="https://engineerspark.dev" style="color: #4F46E5; text-decoration: none; font-weight: bold;">Engineer Spark Website</a>')
        link.setOpenExternalLinks(True)
        link.setAlignment(Qt.AlignCenter)
        link.setStyleSheet("font-size: 12px;")
        right_layout.addWidget(link)
        
        main_layout.addWidget(right_panel, stretch=3)
        
        self.update_recent(self.recent_projects)

    def _start(self):
        if callable(self.on_start):
            self.on_start()

    def _open_recent_project(self, item):
        if callable(self.on_open_project):
            file_path = item.data(Qt.UserRole)
            self.on_open_project(file_path)

    def update_recent(self, projects):
        self.recent_list.clear()
        if not projects:
            empty = QListWidgetItem("No recent projects yet / لا توجد مشاريع سابقة")
            empty.setFlags(Qt.NoItemFlags)
            empty.setTextAlignment(Qt.AlignCenter)
            self.recent_list.addItem(empty)
            return
        for project in projects:
            label = os.path.basename(project)
            item = QListWidgetItem("📁  " + label)
            item.setData(Qt.UserRole, project)
            item.setToolTip(project)
            self.recent_list.addItem(item)

    def apply_theme(self, theme):
        if theme == "light":
            self.setStyleSheet("""
                StartupScreen {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #F3F4F6, stop:1 #E5E7EB);
                }
                QFrame {
                    background-color: #FFFFFF;
                    border: 1px solid #E5E7EB;
                    border-radius: 16px;
                }
                QLabel {
                    border: none;
                    background: transparent;
                    color: #1F2937;
                }
                QListWidget {
                    background-color: #F9FAFB;
                    border: 1px solid #E5E7EB;
                    border-radius: 12px;
                    padding: 8px;
                    color: #1F2937;
                }
                QListWidget::item {
                    background-color: #FFFFFF;
                    border: 1px solid #F3F4F6;
                    border-radius: 8px;
                    padding: 10px;
                    margin: 4px 0px;
                    color: #374151;
                }
                QListWidget::item:hover {
                    background-color: #EEF2F6;
                    border: 1px solid #4F46E5;
                }
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4F46E5, stop:1 #6366F1);
                    color: #FFFFFF;
                    border: none;
                    border-radius: 12px;
                    font-size: 14px;
                    font-weight: bold;
                    padding: 0px 24px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4338CA, stop:1 #4F46E5);
                }
                QPushButton:pressed {
                    background: #3730A3;
                }
            """)
            self.logo_card.setStyleSheet("background-color: #FFFFFF; border: 1.5px solid #E5E7EB; border-radius: 24px;")
            self.left_panel.setStyleSheet("background-color: #FFFFFF; border: 1px solid #E5E7EB;")
            self.info_card.setStyleSheet("background-color: #EEF2F6; border: 1px solid #E5E7EB; color: #4B5563;")
        else:
            # Dark Modern Theme
            self.setStyleSheet("""
                StartupScreen {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0F0F13, stop:1 #1C1C24);
                }
                QFrame {
                    background-color: #16161F;
                    border: 1px solid #2B2B38;
                    border-radius: 16px;
                }
                QLabel {
                    border: none;
                    background: transparent;
                    color: #E5E7EB;
                }
                QListWidget {
                    background-color: #111116;
                    border: 1px solid #2B2B38;
                    border-radius: 12px;
                    padding: 8px;
                    color: #E5E7EB;
                }
                QListWidget::item {
                    background-color: #16161F;
                    border: 1px solid #1C1C24;
                    border-radius: 8px;
                    padding: 10px;
                    margin: 4px 0px;
                    color: #D1D5DB;
                }
                QListWidget::item:hover {
                    background-color: #242432;
                    border: 1px solid #6366F1;
                }
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366F1, stop:1 #818CF8);
                    color: #FFFFFF;
                    border: none;
                    border-radius: 12px;
                    font-size: 14px;
                    font-weight: bold;
                    padding: 0px 24px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4F46E5, stop:1 #6366F1);
                }
                QPushButton:pressed {
                    background: #3730A3;
                }
            """)
            self.logo_card.setStyleSheet("background-color: #1E1E2A; border: 1.5px solid #2B2B38; border-radius: 24px;")
            self.left_panel.setStyleSheet("background-color: #16161F; border: 1px solid #2B2B38;")
            self.info_card.setStyleSheet("background-color: #1E1E2A; border: 1px solid #2B2B38; color: #9CA3AF;")
