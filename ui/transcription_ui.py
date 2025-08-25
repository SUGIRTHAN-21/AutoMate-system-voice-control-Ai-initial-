from PyQt5.QtWidgets import QWidget, QTextEdit, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont
from utils.storage import load_config

class TranscriptionPopup(QWidget):
    text_confirmed = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.config = load_config()
        
        # Initialize all timers first
        self.auto_confirm_timer = QTimer()
        self.auto_confirm_timer.setSingleShot(True)
        self.auto_confirm_timer.timeout.connect(self.auto_confirm)
        
        # Initialize countdown timer and counter
        self.countdown_timer = QTimer()
        self.countdown_timer.timeout.connect(self.update_countdown)
        self.countdown_remaining = 0
        
        self.setup_ui()
        
    def setup_ui(self):
        size = self.config['ui']['transcription_popup']['size']
        self.resize(size[0], size[1])
        
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint | 
            Qt.FramelessWindowHint | 
            Qt.Tool
        )
        
        layout = QVBoxLayout()
        
        # Add status label
        self.status_label = QLabel("Press Enter to confirm, Esc to cancel")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: gray; font-size: 10px; padding: 2px;")
        
        # Add countdown label
        self.countdown_label = QLabel("")
        self.countdown_label.setAlignment(Qt.AlignCenter)
        self.countdown_label.setStyleSheet("color: orange; font-weight: bold; padding: 2px;")
        
        self.text_edit = QTextEdit()
        font = QFont()
        font.setPointSize(self.config['ui']['transcription_popup']['font_size'])
        self.text_edit.setFont(font)
        
        layout.addWidget(self.countdown_label)
        layout.addWidget(self.text_edit)
        layout.addWidget(self.status_label)
        self.setLayout(layout)
        
        screen = self.screen().geometry()
        self.move(screen.width() - size[0] - 20, 140)
        
        self.hide()
        
    def show_text(self, text):
        print(f"🔍 DEBUG: TranscriptionPopup.show_text() called with: '{text}'")
        self.text_edit.setPlainText(text)
        self.show()
        self.text_edit.setFocus()
        
        # Start auto-confirm timer (5 seconds)
        self.auto_confirm_timer.start(10000)
        
        # Start countdown display
        self.countdown_remaining = 10
        self.update_countdown()
        self.countdown_timer.start(1000)  # Update every second
        
        print("🔍 DEBUG: Transcription popup shown with auto-confirm timer")
        
    def update_countdown(self):
        if self.countdown_remaining > 0:
            self.countdown_label.setText(f"Auto-confirming in {self.countdown_remaining}s...")
            self.countdown_remaining -= 1
        else:
            self.countdown_label.setText("Confirming...")
            
    def auto_confirm(self):
        """Automatically confirm the text after timeout"""
        print("🔍 DEBUG: Auto-confirming transcription...")
        text = self.text_edit.toPlainText().strip()
        if text:
            print(f"🔍 DEBUG: Emitting text_confirmed signal with: '{text}'")
            self.text_confirmed.emit(text)
        else:
            print("🔍 DEBUG: No text to confirm")
        self.hide()
        
    def manual_confirm(self):
        """Manually confirm the text (called by Enter key)"""
        print("🔍 DEBUG: Manual confirmation...")
        # Stop the auto-confirm timer
        self.auto_confirm_timer.stop()
        self.countdown_timer.stop()
        
        text = self.text_edit.toPlainText().strip()
        if text:
            print(f"🔍 DEBUG: Emitting text_confirmed signal with: '{text}'")
            self.text_confirmed.emit(text)
        else:
            print("🔍 DEBUG: No text to confirm")
        self.hide()
        
    def cancel(self):
        """Cancel the transcription"""
        print("🔍 DEBUG: Transcription cancelled")
        self.auto_confirm_timer.stop()
        self.countdown_timer.stop()
        self.hide()
        
    def hide(self):
        """Override hide to stop timers"""
        self.auto_confirm_timer.stop()
        self.countdown_timer.stop()
        self.countdown_label.setText("")
        super().hide()
        
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            self.manual_confirm()
        elif event.key() == Qt.Key_Escape:
            self.cancel()
        else:
            super().keyPressEvent(event)