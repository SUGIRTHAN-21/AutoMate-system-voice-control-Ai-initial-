from PyQt5.QtWidgets import QWidget, QLineEdit, QVBoxLayout, QDesktopWidget
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QPen, QColor, QFont
import colorsys
from core.search_handler import SearchHandler

class RainbowLineEdit(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.hue = 0
        self.border_width = 4
        self.setStyleSheet("""
            QLineEdit {
                background-color: black;
                color: white;
                border: none;
                padding: 20px;
                font-size: 28px;
                border-radius: 15px;
            }
        """)
        font = QFont("Arial", 28, QFont.Normal)
        self.setFont(font)
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self.update_rainbow)
        self.animation_timer.start(30)
        
    def update_rainbow(self):
        self.hue = (self.hue + 2) % 360
        self.update()
        
    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rgb = colorsys.hsv_to_rgb(self.hue / 360.0, 1.0, 1.0)
        color = QColor(int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255))
        pen = QPen(color, self.border_width)
        painter.setPen(pen)
        painter.drawRoundedRect(
            self.border_width // 2, 
            self.border_width // 2, 
            self.width() - self.border_width, 
            self.height() - self.border_width, 
            15, 15
        )


class SearchUI(QWidget):
    def __init__(self):
        super().__init__()
        self.search_handler = SearchHandler()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("WHYNOT Search")
        self.setGeometry(0, 0, 900, 180)
        self.center_on_screen()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(25, 25, 25, 25)
        
        self.search_box = RainbowLineEdit()
        self.search_box.setPlaceholderText("Type your question or 'open [app]'...")
        self.search_box.returnPressed.connect(self.handle_search)
        
        layout.addWidget(self.search_box)
        self.setLayout(layout)
        self.setStyleSheet("background: transparent;")
        self.search_box.setFocus()
        
    def center_on_screen(self):
        screen = QDesktopWidget().screenGeometry()
        window = self.geometry()
        x = screen.width() - window.width() - 20
        y = 20
        self.move(x, y)
        
    def handle_search(self):
        query = self.search_box.text().strip()
        if not query:
            return
            
        if query.lower().startswith("open "):
            app_name = query[5:].strip()
            self.search_handler.open_application(app_name)
        else:
            self.search_handler.search_ai_platforms(query)
            
        self.search_box.clear()
        
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()
        super().keyPressEvent(event)