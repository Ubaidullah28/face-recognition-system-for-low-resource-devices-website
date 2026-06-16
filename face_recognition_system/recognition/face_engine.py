# import numpy as np
# import cv2
# from insightface.app import FaceAnalysis

# class FaceEngine:

#     def __init__(self):
#         self.app = FaceAnalysis(name='buffalo_l')
#         self.app.prepare(ctx_id=-1, det_size=(640, 640))

#     def get_embedding(self, frame):
#         faces = self.app.get(frame)
#         if not faces:
#             return None, None
#         face = sorted(faces, key=lambda x: x.det_score, reverse=True)[0]
#         return face.normed_embedding, face.bbox

#     @staticmethod
#     def cosine_similarity(a, b):
#         return float(np.dot(a, b))









import cv2
import numpy as np
from insightface.app import FaceAnalysis


class FaceEngine:

    def __init__(self):
        self.app = FaceAnalysis(name='buffalo_l')
        self.app.prepare(ctx_id=-1, det_size=(640, 640))

    def detect(self, frame):
        """Detect faces in frame"""
        return self.app.get(frame)

    def get_best_face(self, frame):
        faces = self.detect(frame)

        if not faces:
            return None

        faces.sort(key=lambda f: float(f.det_score), reverse=True)

        return faces[0]

    def get_embedding(self, frame):
        face = self.get_best_face(frame)

        if face is None:
            return None, None

        return face.normed_embedding, face.bbox

    @staticmethod
    def cosine_similarity(a, b):

        a = a.astype(np.float32)
        b = b.astype(np.float32)

        denom = np.linalg.norm(a) * np.linalg.norm(b)

        if denom == 0:
            return -1.0

        return float(np.dot(a, b) / denom)