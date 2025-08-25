import threading
import time
from PyQt5.QtCore import QObject, pyqtSignal
from ui.camera_widget import CameraWidget
from ui.transcription_ui import TranscriptionPopup
from core.face_recog import FaceRecognition
from core.stt import WhisperSTT
from core.audio_manager import AudioManager
from core.command_processor import CommandProcessor
from utils.logger_cfg import setup_logger

class AppController(QObject):
    face_detected = pyqtSignal(bool)
    transcription_ready = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        print("Initializing AppController...")
        self.logger = setup_logger(__name__)
        self.is_authorized = False
        self.is_listening = False
        self.audio_thread_running = True
        self.listen_cooldown = False  # Add cooldown flag
        self.consecutive_failures = 0  # Move this to class level so process_command can reset it
        
        print("Loading components...")
        try:
            self.face_recog = FaceRecognition()
            print("Face recognition loaded")
            
            self.stt = WhisperSTT()
            print("Whisper STT loaded")
            
            self.audio_manager = AudioManager()
            print("Audio manager loaded")
            
            self.command_processor = CommandProcessor()
            print("Command processor loaded")
            
            self.camera_widget = CameraWidget()
            print("Camera widget loaded")
            
            self.transcription_popup = TranscriptionPopup()
            print("Transcription popup loaded")
            
        except Exception as e:
            print(f"Error during initialization: {e}")
            raise
        
        self.face_detected.connect(self.on_face_detection)
        self.transcription_ready.connect(self.show_transcription)
        
        # Connect transcription popup signal once during initialization
        self.transcription_popup.text_confirmed.connect(self.process_command)
        print("🔍 DEBUG: transcription_popup.text_confirmed signal connected")
        
    def start(self):
        print("Showing camera widget...")
        self.camera_widget.show()
        print("Camera widget shown")
        
        print("Starting face detection...")
        self.start_face_detection()
        print("Face detection started")
        
        print("Starting audio monitoring...")
        self.start_audio_monitoring()
        print("Audio monitoring started")
        
        print("All systems ready")
        
    def start_face_detection(self):
        def face_loop():
            while self.audio_thread_running:
                try:
                    is_face, frame = self.face_recog.detect_face()
                    self.camera_widget.update_frame(frame)
                    self.face_detected.emit(is_face)
                    time.sleep(0.1)
                except Exception as e:
                    print(f"Error in face detection: {e}")
                    time.sleep(1)
        
        threading.Thread(target=face_loop, daemon=True).start()
        
    def start_audio_monitoring(self):
        def audio_loop():
            last_auth_state = False
            max_failures = 5  # Increased from 3 to 5 to be less aggressive
            
            while self.audio_thread_running:
                try:
                    print(f"🔍 DEBUG: is_authorized={self.is_authorized}, is_listening={self.is_listening}, listen_cooldown={self.listen_cooldown}, failures={self.consecutive_failures}")
                    
                    # Only proceed if authorized, not currently listening, and not in cooldown
                    if self.is_authorized and not self.is_listening and not self.listen_cooldown:
                        if not last_auth_state:
                            print("✅ Face detected - Audio monitoring active")
                            last_auth_state = True
                        
                        # Check for too many consecutive failures
                        if self.consecutive_failures >= max_failures:
                            print(f"⚠️ Too many consecutive failures ({self.consecutive_failures}). Entering cooldown...")
                            self.listen_cooldown = True
                            self.consecutive_failures = 0  # Reset failures when entering cooldown
                            threading.Timer(15.0, self.reset_cooldown).start()  # 15 second cooldown
                            continue
                            
                        self.is_listening = True
                        print("🎤 Start speaking... (3 sec silence = stop)")
                        
                        # Record until silence is found
                        print("🔍 DEBUG: Calling listen_until_silence()...")
                        audio_data = self.audio_manager.listen_until_silence()
                        print(f"🔍 DEBUG: audio_data type: {type(audio_data)}, is None: {audio_data is None}")
                        
                        if audio_data is not None and len(audio_data) > 0:
                            print("🔄 Processing audio...")
                            text = self.stt.transcribe(audio_data)
                            print(f"🔍 DEBUG: transcribed text: '{text}', length: {len(text.strip()) if text else 0}")
                            
                            if text and text.strip() and len(text.strip()) > 2:  # Must be at least 3 characters
                                print(f"📝 Transcribed: {text}")
                                print("🔍 DEBUG: Emitting transcription_ready signal...")
                                self.transcription_ready.emit(text)
                                print("🔍 DEBUG: Signal emitted, waiting for popup...")
                                self.consecutive_failures = 0  # Reset failure counter on successful transcription
                            else:
                                print("⚠️ No meaningful speech detected in transcription.")
                                self.consecutive_failures += 1
                        else:
                            print("⚠️ No audio data received or empty audio data.")
                            self.consecutive_failures += 1
                            
                        self.is_listening = False
                        
                        # Add mandatory delay between listening sessions
                        print("⏳ Waiting 4 seconds before next listen cycle...")
                        time.sleep(4)  # Increased delay to reduce rapid failures
                        
                    elif not self.is_authorized:
                        if last_auth_state:
                            print("❌ Face not detected - Audio monitoring paused")
                            last_auth_state = False
                            self.consecutive_failures = 0  # Reset failures when not authorized
                        time.sleep(1)  # Check less frequently when not authorized
                        
                    elif self.listen_cooldown:
                        print("❄️ In cooldown mode...")
                        time.sleep(3)
                        
                    else:
                        # Currently listening, wait a bit
                        time.sleep(0.5)
                        
                except Exception as e:
                    print(f"❌ Error in audio monitoring: {e}")
                    self.is_listening = False
                    self.consecutive_failures += 1
                    time.sleep(2)
        
        threading.Thread(target=audio_loop, daemon=True).start()
    
    def reset_cooldown(self):
        """Reset the listen cooldown flag"""
        print("✅ Cooldown reset - Audio monitoring resumed")
        self.listen_cooldown = False
        self.consecutive_failures = 0  # Also reset failures when cooldown resets
        
    def on_face_detection(self, detected):
        self.is_authorized = detected
        self.camera_widget.set_authorized(detected)
        
    def show_transcription(self, text):
        print(f"🔍 DEBUG: show_transcription called with: '{text}'")
        if text.strip():
            print("🔍 DEBUG: Showing transcription popup...")
            self.transcription_popup.show_text(text)
            print("🔍 DEBUG: Transcription popup shown")
        else:
            print("🔍 DEBUG: Empty text, not showing popup")
            
    def process_command(self, command):
        print(f"🔍 DEBUG: process_command called with: '{command}'")
        try:
            print("🔍 DEBUG: Calling command_processor.execute()...")
            result = self.command_processor.execute(command)
            print(f"🔍 DEBUG: Command execution result: {result}")
            
            # Reset failure counter after successful command processing
            self.consecutive_failures = 0
            print("✅ Command processed successfully - Reset failure counter")
            
        except Exception as e:
            print(f"❌ Error processing command: {e}")
            import traceback
            traceback.print_exc()
            
    def stop(self):
        """Clean shutdown method"""
        print("Stopping AppController...")
        self.audio_thread_running = False