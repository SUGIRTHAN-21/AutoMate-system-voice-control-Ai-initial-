import numpy as np
from faster_whisper import WhisperModel
from utils.storage import load_config
from utils.logger_cfg import setup_logger

class WhisperSTT:
    def __init__(self):
        self.config = load_config()
        self.logger = setup_logger(__name__)
        model_size = self.config['whisper']['model_size']
        print(f"Loading Whisper model: {model_size}")
        try:
            self.model = WhisperModel(
                model_size,
                device="cpu",       # Use "cuda" if you have GPU
                compute_type="int8" # Lightweight inference
            )
            print("Whisper model loaded successfully")
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
            raise

    def transcribe(self, audio_data):
        """Convert raw audio (np.int16 array) into text"""
        try:
            if audio_data is None or len(audio_data) == 0:
                return ""

            # Convert int16 PCM → float32 for Whisper
            audio_float = audio_data.astype(np.float32) / 32768.0

            # Transcribe with VAD disabled to avoid onnxruntime
            segments, _ = self.model.transcribe(
                audio_float,
                language=self.config['whisper']['language'],
                temperature=0.0,
                vad_filter=False   # Disabled to prevent DLL/load errors
            )

            # Combine all segments into a single string
            text = "".join([seg.text for seg in segments]).strip()
            return text

        except Exception as e:
            self.logger.error(f"Transcription error: {e}")
            return ""
