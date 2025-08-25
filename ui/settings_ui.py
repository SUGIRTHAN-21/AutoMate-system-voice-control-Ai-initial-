from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox, QSpinBox, QCheckBox
from PyQt5.QtCore import pyqtSignal
import yaml

class SettingsUI(QDialog):
    settings_changed = pyqtSignal(dict)
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        self.setWindowTitle("Jarvis Settings")
        self.setGeometry(200, 200, 400, 500)
        
        layout = QVBoxLayout()
        
        # Face Recognition Settings
        layout.addWidget(QLabel("Face Recognition:"))
        
        tolerance_layout = QHBoxLayout()
        tolerance_layout.addWidget(QLabel("Tolerance:"))
        self.tolerance_spin = QSpinBox()
        self.tolerance_spin.setRange(1, 100)
        self.tolerance_spin.setValue(60)
        tolerance_layout.addWidget(self.tolerance_spin)
        layout.addLayout(tolerance_layout)
        
        # Voice Settings
        layout.addWidget(QLabel("Voice Settings:"))
        
        engine_layout = QHBoxLayout()
        engine_layout.addWidget(QLabel("STT Engine:"))
        self.engine_combo = QComboBox()
        self.engine_combo.addItems(["vosk", "google"])
        engine_layout.addWidget(self.engine_combo)
        layout.addLayout(engine_layout)
        
        # Typing Settings
        layout.addWidget(QLabel("Typing Settings:"))
        
        wpm_layout = QHBoxLayout()
        wpm_layout.addWidget(QLabel("WPM:"))
        self.wpm_spin = QSpinBox()
        self.wpm_spin.setRange(50, 300)
        self.wpm_spin.setValue(120)
        wpm_layout.addWidget(self.wpm_spin)
        layout.addLayout(wpm_layout)
        
        # Browser Settings
        layout.addWidget(QLabel("Browser Settings:"))
        
        browser_layout = QHBoxLayout()
        browser_layout.addWidget(QLabel("Default Service:"))
        self.service_combo = QComboBox()
        self.service_combo.addItems(["chatgpt", "claude", "grok"])
        browser_layout.addWidget(self.service_combo)
        layout.addLayout(browser_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Save")
        self.cancel_button = QPushButton("Cancel")
        self.save_button.clicked.connect(self.save_settings)
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_settings(self):
        self.tolerance_spin.setValue(int(self.config['face_verification']['tolerance'] * 100))
        self.engine_combo.setCurrentText(self.config['voice']['engine'])
        self.wpm_spin.setValue(self.config['typing']['speed_wpm'])
        # Add more setting loads as needed
    
    def save_settings(self):
        new_config = self.config.copy()
        new_config['face_verification']['tolerance'] = self.tolerance_spin.value() / 100.0
        new_config['voice']['engine'] = self.engine_combo.currentText()
        new_config['typing']['speed_wpm'] = self.wpm_spin.value()
        
        with open('config/config.yaml', 'w') as f:
            yaml.dump(new_config, f)
        
        self.settings_changed.emit(new_config)
        self.accept()