import onnxruntime as ort
import numpy as np
import cv2

class GenderEngine:

    def __init__(self):
        self.session = ort.InferenceSession("models/gender_mobilenetv3.onnx")

    def predict(self, face_crop):
        try:
            img = cv2.resize(face_crop, (224, 224))
            img = img.astype(np.float32) / 255.0
            img = np.transpose(img, (2,0,1))
            img = np.expand_dims(img, axis=0)

            outputs = self.session.run(None, {'pixel_values': img})
            gender = np.argmax(outputs[0])
            return "Male" if gender == 0 else "Female"
        except Exception as e:
            print(f"Gender prediction error: {e}")
            return "Unknown"