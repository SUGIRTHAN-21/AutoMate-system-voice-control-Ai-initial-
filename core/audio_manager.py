import pyaudio
import numpy as np
import time
from utils.storage import load_config
from utils.logger_cfg import setup_logger

class AudioManager:
    def __init__(self):
        self.config = load_config()
        self.logger = setup_logger(__name__)
        self.p = pyaudio.PyAudio()
        
        self.sample_rate = self.config['audio']['sample_rate']
        self.channels = self.config['audio']['channels']
        self.chunk_size = self.config['audio']['chunk_size']
        
        # silence detection params
        self.silence_threshold = 200       # adjust for sensitivity
        self.silence_duration = 3.0        # seconds of silence before stopping
        
        self.is_recording = False

    def start_stream(self):
        return self.p.open(
            format=pyaudio.paInt16,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size
        )

    def listen_until_silence(self):
        """Record until 3 sec silence detected, then return numpy array."""
        if self.is_recording:
            return None

        self.is_recording = True
        stream = self.start_stream()
        frames = []

        try:
            print("🎤 Listening...")
            silence_start = None

            while True:
                data = stream.read(self.chunk_size, exception_on_overflow=False)
                frames.append(data)

                # convert to numpy for energy check
                audio_chunk = np.frombuffer(data, dtype=np.int16)
                rms = np.sqrt(np.mean(audio_chunk.astype(float) ** 2))

                if rms < self.silence_threshold:
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start >= self.silence_duration:
                        # enough silence -> stop
                        break
                else:
                    silence_start = None  # reset silence timer

            stream.stop_stream()
            stream.close()

            audio_data = b''.join(frames)
            audio_array = np.frombuffer(audio_data, dtype=np.int16)

            if self.has_voice_activity(audio_array):
                self.is_recording = False
                return audio_array
            else:
                print("⚠️ No speech detected")
                self.is_recording = False
                return None

        except Exception as e:
            self.logger.error(f"Recording error: {e}")
            try:
                stream.stop_stream()
                stream.close()
            except:
                pass
            self.is_recording = False
            return None

    def has_voice_activity(self, audio_data):
        if len(audio_data) == 0:
            return False
        rms = np.sqrt(np.mean(audio_data.astype(float) ** 2))
        return rms > self.silence_threshold

    def __del__(self):
        if hasattr(self, 'p'):
            self.p.terminate()
