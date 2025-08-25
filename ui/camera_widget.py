import cv2
import numpy as np
from PyQt5.QtWidgets import QWidget, QLabel
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap, QImage, QPainter, QPen
from utils.storage import load_config

class CameraWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.is_authorized = False
        self.setup_ui()
        
    def setup_ui(self):
        size = self.config['ui']['camera_widget']['size']
        self.resize(size[0], size[1])
        
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.FramelessWindowHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        screen = self.screen().geometry()
        self.move(screen.width() - size[0] - 20, 20)
        
        self.label = QLabel(self)
        self.label.resize(size[0], size[1])
        
    def update_frame(self, frame):
        if frame is not None:
            height, width, channel = frame.shape
            bytes_per_line = 3 * width
            q_image = QImage(frame.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
            
            pixmap = QPixmap.fromImage(q_image)
            pixmap = pixmap.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            
            painter = QPainter(pixmap)
            pen = QPen(Qt.green if self.is_authorized else Qt.red)
            pen.setWidth(self.config['ui']['camera_widget']['border_width'])
            painter.setPen(pen)
            painter.drawRect(pixmap.rect())
            painter.end()
            
            self.label.setPixmap(pixmap)
    
    def set_authorized(self, authorized):
        self.is_authorized = authorized