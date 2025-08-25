import cv2
import numpy as np
from utils.storage import load_config

class FaceRecognition:
    def __init__(self):
        self.config = load_config()
        print("Opening camera...")
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            print("Error: Could not open camera")
            raise Exception("Camera not available")
        print("Camera opened successfully")
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
    def detect_face(self):
        ret, frame = self.cap.read()
        if not ret:
            return False, None
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        
        return len(faces) > 0, frame
    
    def __del__(self):
        if hasattr(self, 'cap'):
            self.cap.release()