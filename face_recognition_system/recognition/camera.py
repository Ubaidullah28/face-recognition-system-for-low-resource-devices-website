
































# camera.py  (V3 Ultra Smooth / No Blink / No Delay)

import cv2
import time
import threading
import numpy as np
import requests
from sympy import python

from recognition.face_engine import FaceEngine
from recognition.gender_engine import GenderEngine
from core.models import Person, Attendance
from django.utils.timezone import localtime

face_engine = FaceEngine()
gender_engine = GenderEngine()

SIMILARITY_THRESHOLD = 0.50


class Camera:
    def __init__(self, index=0):
        self.cap = cv2.VideoCapture(index)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        self.running = True
        

        # self.trackers = []
        # self.track_lock = threading.Lock()



        self.frame = None
        self.frame_lock = threading.Lock()

        self.jpg = None
        self.jpg_lock = threading.Lock()

        self.face_boxes = []
        self.face_lock = threading.Lock()

        self.last_detect = 0
        self.detect_interval = 0.10

        self.person_cache = {}
        self.cache_time = 0

        self.last_seen = {}
        self.last_alert = None
        self.alert_sent = False

        self.gender_counter = 0

        self.update_person_cache()

        #threading.Thread(target=self.tracker_loop, daemon=True).start()
        threading.Thread(target=self.capture_loop, daemon=True).start()
        time.sleep(0.2)
        threading.Thread(target=self.detect_loop, daemon=True).start()
        threading.Thread(target=self.render_loop, daemon=True).start()


    # ---------------------------------------------------
    def capture_loop(self):
        while self.running:
            ok, frm = self.cap.read()

            if not ok:
                continue

            frm = cv2.resize(frm, (640, 480))

            with self.frame_lock:
                self.frame = frm

    # ---------------------------------------------------
    # def detect_loop(self):
    #     while self.running:

    #         if time.time() - self.last_detect < self.detect_interval:
    #             time.sleep(0.01)
    #             continue

    #         self.last_detect = time.time()

    #         with self.frame_lock:
    #             if self.frame is None:
    #                 continue
    #             frm = self.frame.copy()

    #         try:
    #             small = cv2.resize(frm,(256,192))
    #             faces = face_engine.detect(small)
    #             # Scale back face boxes to original size
    #             for f in faces:
    #                 f.bbox = (f.bbox * 2).astype(int)
                    
    #         except:
    #             faces = []

    #         new_boxes = []

    #         for face in faces:
    #             try:
    #                 bbox = face.bbox.astype(int)
    #                 emb = face.normed_embedding

    #                 x1, y1, x2, y2 = bbox
    #                 x1 = max(0, x1)
    #                 y1 = max(0, y1)
    #                 x2 = min(639, x2)
    #                 y2 = min(479, y2)

    #                 pid, score = self.recognize(emb)

    #                 if pid:
    #                     pdata = self.person_cache[pid]
    #                     label = f"{pdata['name']} ({pdata['reg_no']})"

    #                     threading.Thread(
    #                         target=self.mark_attendance,
    #                         args=(pid, pdata["name"]),
    #                         daemon=True
    #                     ).start()
    #                 else:
    #                     label = "Unknown"

    #                 crop = frm[y1:y2, x1:x2]

    #                 gender = "Unknown"

    #                 if crop.size > 0:
    #                     try:
    #                         gender = gender_engine.predict(crop)
    #                     except:
    #                         pass

    #                 label += f" | {gender}"

    #                 new_boxes.append({
    #                     "bbox": [x1, y1, x2, y2],
    #                     "label": label,
    #                     "last_seen": time.time()
    #                 })

    #             except:
    #                 pass

    #         with self.face_lock:
    #             self.face_boxes = new_boxes



    def detect_loop(self):
        while self.running:

            if time.time() - self.last_detect < self.detect_interval:
                time.sleep(0.01)
                continue

            self.last_detect = time.time()

            with self.frame_lock:
                if self.frame is None:
                    continue
                frm = self.frame.copy()
            


            # # ALWAYS TAKE LATEST FRAME (NO STALE)
            # frm = None
            # while True:
            #     with self.frame_lock:
            #         if self.frame is not None:
            #             frm = self.frame.copy()
            #     break

            # if frm is None:
            #     continue



            try:
                small = cv2.resize(frm, (254, 192))
                faces = face_engine.detect(small)

                for f in faces:
                    f.bbox = (f.bbox * 2).astype(int)

            except:
                faces = []

            new_boxes = []

            for face in faces:
                try:
                    bbox = face.bbox.astype(int)
                    emb = face.normed_embedding

                    x1, y1, x2, y2 = bbox
                    x1 = max(0, x1)
                    y1 = max(0, y1)
                    x2 = min(639, x2)
                    y2 = min(479, y2)

                    pid, score = self.recognize(emb)

                    if pid:
                        pdata = self.person_cache[pid]
                        label = f"{pdata['name']} ({pdata['reg_no']})"

                        threading.Thread(
                            target=self.mark_attendance,
                            args=(pid, pdata['name']),
                            daemon=True
                        ).start()
                    else:
                        label = "Unknown"

                    crop = frm[y1:y2, x1:x2]

                    # -----------------------------
                    # Optimized Gender Prediction
                    # -----------------------------
                    gender = "..."

                    self.gender_counter += 1

                    if crop.size > 0:
                        if self.gender_counter % 4 == 0:
                            try:
                                gender = gender_engine.predict(crop)
                            except:
                                gender = "..."

                    label += f" | {gender}"

                    new_boxes.append({
                        "bbox": [x1, y1, x2, y2],
                        "label": label,
                        "last_seen": time.time()
                    })

                    
                    # create tracker
                    # tracker = cv2.TrackerCSRT_create()
                    # tracker.init(frm, (x1, y1, x2-x1, y2-y1))

                    # with self.track_lock:
                    #     self.trackers.append({
                    #         "tracker": tracker,
                    #         "label": label
                    #     })

                    # new_boxes.append({
                    #     "bbox": [x1, y1, x2, y2],
                    #     "label": label,
                    #     "last_seen": time.time()
                    # })



                except:
                    pass

            with self.face_lock:
                self.face_boxes = new_boxes
            



    def send_phone_notification(self, msg):
        try:
            requests.post(
                "https://ntfy.sh/attendance-adnan",
                data=msg.encode("utf-8"),
                headers={
                    "Title": "Attendance System",
                    "Priority": "max",
                    "Tags": "white_check_mark"
                },
                timeout=3
)


        except:
            pass
    
    # ---------------------------------------------------
    def render_loop(self):
        while self.running:

            with self.frame_lock:
                if self.frame is None:
                    continue
                frm = self.frame.copy()

            
            with self.face_lock:
                boxes = self.face_boxes.copy()

            # if not boxes:
            #     time.sleep(0.005)
            #     continue


            for f in boxes:
                x1, y1, x2, y2 = f["bbox"]
                label = f["label"]

                color = (0, 255, 0)
                if label.startswith("Unknown"):
                    color = (0, 0, 255)

                cv2.rectangle(frm, (x1, y1), (x2, y2), color, 2)

                (tw, th), _ = cv2.getTextSize(
                    label,
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    1
                )

                yy = max(y1 - 8, th + 5)

                cv2.rectangle(
                    frm,
                    (x1, yy - th - 6),
                    (x1 + tw + 6, yy + 2),
                    color,
                    -1
                )

                cv2.putText(
                    frm,
                    label,
                    (x1 + 3, yy),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 255, 255),
                    1,
                    cv2.LINE_AA
                )

            ok, buf = cv2.imencode(
                ".jpg",
                frm,
                [cv2.IMWRITE_JPEG_QUALITY, 80]
            )

            if ok:
                with self.jpg_lock:
                    self.jpg = buf.tobytes()

            time.sleep(0.01)

    # ---------------------------------------------------
    def get_frame(self):
        with self.jpg_lock:
            return self.jpg

    # ---------------------------------------------------
    def update_person_cache(self):
        self.person_cache = {}

        for p in Person.objects.all():
            self.person_cache[p.id] = {
                "name": p.full_name,
                "reg_no": p.reg_no,
                "embedding": np.frombuffer(p.embedding, dtype=np.float32)
            }

        self.cache_time = time.time()

    # ---------------------------------------------------
    def recognize(self, emb):
        best_id = None
        best_score = 0

        for pid, p in self.person_cache.items():

            score = face_engine.cosine_similarity(
                p["embedding"],
                emb
            )

            if score > best_score:
                best_score = score
                best_id = pid

        if best_score >= SIMILARITY_THRESHOLD:
            return best_id, best_score

        return None, 0

    # ---------------------------------------------------
    def mark_attendance(self, pid, name):

        now = localtime()

        if pid in self.last_seen:
            if (now - self.last_seen[pid]).total_seconds() < 180:
                return

        self.last_seen[pid] = now

        today = now.date()

        rec = Attendance.objects.filter(
            person_id=pid,
            date=today
        ).first()

        if rec is None:
            Attendance.objects.create(
                person_id=pid,
                date=today,
                entry_time=now
            )
            self.last_alert = f"{name} Entry Marked"
            self.send_phone_notification(f"{name} Entry Marked")

        elif rec.exit_time is None:
            rec.exit_time = now
            rec.save()
            self.last_alert = f"{name} Exit Marked"
            self.send_phone_notification(f"{name} Exit Marked")

        self.alert_sent = False

    # ---------------------------------------------------
    def release(self):
        self.running = False
        self.cap.release()


    
    # def tracker_loop(self):
    #     while self.running:

    #         with self.frame_lock:
    #             if self.frame is None:
    #                 continue
    #             frm = self.frame.copy()

    #         updated_boxes = []

    #         with self.track_lock:
    #             new_trackers = []

    #             for t in self.trackers:
    #                 tracker = t["tracker"]
    #                 ok, box = tracker.update(frm)

    #                 if ok:
    #                     x, y, w, h = [int(v) for v in box]

    #                     updated_boxes.append({
    #                         "bbox": [x, y, x+w, y+h],
    #                         "label": t["label"],
    #                         "last_seen": time.time()
    #                     })

    #                     new_trackers.append(t)

    #             self.trackers = new_trackers

    #         with self.face_lock:
    #             self.face_boxes = updated_boxes

    #         time.sleep(0.01)

























































# # camera.py  (V3 Ultra Smooth / No Blink / No Delay)

# import cv2
# import time
# import threading
# import numpy as np
# import requests
# from sympy import python

# from recognition.face_engine import FaceEngine
# from recognition.gender_engine import GenderEngine
# from core.models import Person, Attendance
# from django.utils.timezone import localtime

# face_engine = FaceEngine()
# gender_engine = GenderEngine()

# SIMILARITY_THRESHOLD = 0.50


# class Camera:
#     def __init__(self, index=0):
#         self.cap = cv2.VideoCapture(index)
#         self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
#         self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
#         self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
#         self.cap.set(cv2.CAP_PROP_FPS, 30)

#         self.running = True

#         self.frame = None
#         self.frame_lock = threading.Lock()

#         self.jpg = None
#         self.jpg_lock = threading.Lock()

#         self.face_boxes = []
#         self.face_lock = threading.Lock()

#         self.last_detect = 0
#         self.detect_interval = 0.10

#         self.person_cache = {}
#         self.cache_time = 0

#         self.last_seen = {}
#         self.last_alert = None
#         self.alert_sent = False

#         self.gender_counter = 0

#         self.update_person_cache()

#         # threading.Thread(target=self.capture_loop, daemon=True).start()
#         # time.sleep(0.2)
#         # threading.Thread(target=self.detect_loop, daemon=True).start()
#         # threading.Thread(target=self.render_loop, daemon=True).start()

#         self.threads_started = False





#     def start(self):
#         if self.threads_started:
#             return

#         self.running = True

#         threading.Thread(target=self.capture_loop, daemon=True).start()
#         time.sleep(0.1)
#         threading.Thread(target=self.detect_loop, daemon=True).start()
#         threading.Thread(target=self.render_loop, daemon=True).start()

#         self.threads_started = True



#     # ---------------------------------------------------
#     def capture_loop(self):
#         while self.running:
#             ok, frm = self.cap.read()

#             if not ok:
#                 continue

#             frm = cv2.resize(frm, (640, 480))

#             with self.frame_lock:
#                 self.frame = frm

#     # ---------------------------------------------------
#     # def detect_loop(self):
#     #     while self.running:

#     #         if time.time() - self.last_detect < self.detect_interval:
#     #             time.sleep(0.01)
#     #             continue

#     #         self.last_detect = time.time()

#     #         with self.frame_lock:
#     #             if self.frame is None:
#     #                 continue
#     #             frm = self.frame.copy()

#     #         try:
#     #             small = cv2.resize(frm,(256,192))
#     #             faces = face_engine.detect(small)
#     #             # Scale back face boxes to original size
#     #             for f in faces:
#     #                 f.bbox = (f.bbox * 2).astype(int)
                    
#     #         except:
#     #             faces = []

#     #         new_boxes = []

#     #         for face in faces:
#     #             try:
#     #                 bbox = face.bbox.astype(int)
#     #                 emb = face.normed_embedding

#     #                 x1, y1, x2, y2 = bbox
#     #                 x1 = max(0, x1)
#     #                 y1 = max(0, y1)
#     #                 x2 = min(639, x2)
#     #                 y2 = min(479, y2)

#     #                 pid, score = self.recognize(emb)

#     #                 if pid:
#     #                     pdata = self.person_cache[pid]
#     #                     label = f"{pdata['name']} ({pdata['reg_no']})"

#     #                     threading.Thread(
#     #                         target=self.mark_attendance,
#     #                         args=(pid, pdata["name"]),
#     #                         daemon=True
#     #                     ).start()
#     #                 else:
#     #                     label = "Unknown"

#     #                 crop = frm[y1:y2, x1:x2]

#     #                 gender = "Unknown"

#     #                 if crop.size > 0:
#     #                     try:
#     #                         gender = gender_engine.predict(crop)
#     #                     except:
#     #                         pass

#     #                 label += f" | {gender}"

#     #                 new_boxes.append({
#     #                     "bbox": [x1, y1, x2, y2],
#     #                     "label": label,
#     #                     "last_seen": time.time()
#     #                 })

#     #             except:
#     #                 pass

#     #         with self.face_lock:
#     #             self.face_boxes = new_boxes



#     def detect_loop(self):
#         while self.running:

#             if time.time() - self.last_detect < self.detect_interval:
#                 time.sleep(0.01)
#                 continue

#             self.last_detect = time.time()

#             with self.frame_lock:
#                 if self.frame is None:
#                     continue
#                 frm = self.frame.copy()
            


#             # # ALWAYS TAKE LATEST FRAME (NO STALE)
#             # frm = None
#             # while True:
#             #     with self.frame_lock:
#             #         if self.frame is not None:
#             #             frm = self.frame.copy()
#             #     break

#             # if frm is None:
#             #     continue



#             try:
#                 small = cv2.resize(frm, (254, 192))
#                 faces = face_engine.detect(small)

#                 for f in faces:
#                     f.bbox = (f.bbox * 2).astype(int)

#             except:
#                 faces = []

#             new_boxes = []

#             for face in faces:
#                 try:
#                     bbox = face.bbox.astype(int)
#                     emb = face.normed_embedding

#                     x1, y1, x2, y2 = bbox
#                     x1 = max(0, x1)
#                     y1 = max(0, y1)
#                     x2 = min(639, x2)
#                     y2 = min(479, y2)

#                     pid, score = self.recognize(emb)

#                     if pid:
#                         pdata = self.person_cache[pid]
#                         label = f"{pdata['name']} ({pdata['reg_no']})"

#                         threading.Thread(
#                             target=self.mark_attendance,
#                             args=(pid, pdata['name']),
#                             daemon=True
#                         ).start()
#                     else:
#                         label = "Unknown"

#                     crop = frm[y1:y2, x1:x2]

#                     # -----------------------------
#                     # Optimized Gender Prediction
#                     # -----------------------------
#                     gender = "..."

#                     self.gender_counter += 1

#                     if crop.size > 0:
#                         if self.gender_counter % 4 == 0:
#                             try:
#                                 gender = gender_engine.predict(crop)
#                             except:
#                                 gender = "..."

#                     label += f" | {gender}"

#                     new_boxes.append({
#                         "bbox": [x1, y1, x2, y2],
#                         "label": label,
#                         "last_seen": time.time()
#                     })

#                 except:
#                     pass

#             with self.face_lock:
#                 self.face_boxes = new_boxes
            



#     def send_phone_notification(self, msg):
#         try:
#             requests.post(
#                 "https://ntfy.sh/attendance-adnan",
#                 data=msg.encode("utf-8"),
#                 headers={
#                     "Title": "Attendance System",
#                     "Priority": "max",
#                     "Tags": "white_check_mark"
#                 },
#                 timeout=3
# )


#         except:
#             pass
    
#     # ---------------------------------------------------
#     def render_loop(self):
#         while self.running:

#             with self.frame_lock:
#                 if self.frame is None:
#                     continue
#                 frm = self.frame.copy()

            
#             with self.face_lock:
#                 boxes = self.face_boxes.copy()

#             # if not boxes:
#             #     time.sleep(0.005)
#             #     continue


#             for f in boxes:
#                 x1, y1, x2, y2 = f["bbox"]
#                 label = f["label"]

#                 color = (0, 255, 0)
#                 if label.startswith("Unknown"):
#                     color = (0, 0, 255)

#                 cv2.rectangle(frm, (x1, y1), (x2, y2), color, 2)

#                 (tw, th), _ = cv2.getTextSize(
#                     label,
#                     cv2.FONT_HERSHEY_SIMPLEX,
#                     0.55,
#                     1
#                 )

#                 yy = max(y1 - 8, th + 5)

#                 cv2.rectangle(
#                     frm,
#                     (x1, yy - th - 6),
#                     (x1 + tw + 6, yy + 2),
#                     color,
#                     -1
#                 )

#                 cv2.putText(
#                     frm,
#                     label,
#                     (x1 + 3, yy),
#                     cv2.FONT_HERSHEY_SIMPLEX,
#                     0.55,
#                     (255, 255, 255),
#                     1,
#                     cv2.LINE_AA
#                 )

#             ok, buf = cv2.imencode(
#                 ".jpg",
#                 frm,
#                 [cv2.IMWRITE_JPEG_QUALITY, 80]
#             )

#             if ok:
#                 with self.jpg_lock:
#                     self.jpg = buf.tobytes()

#             time.sleep(0.01)

#     # ---------------------------------------------------
#     def get_frame(self):
#         with self.jpg_lock:
#             return self.jpg

#     # ---------------------------------------------------
#     def update_person_cache(self):
#         self.person_cache = {}

#         for p in Person.objects.all():
#             self.person_cache[p.id] = {
#                 "name": p.full_name,
#                 "reg_no": p.reg_no,
#                 "embedding": np.frombuffer(p.embedding, dtype=np.float32)
#             }

#         self.cache_time = time.time()

#     # ---------------------------------------------------
#     def recognize(self, emb):
#         best_id = None
#         best_score = 0

#         for pid, p in self.person_cache.items():

#             score = face_engine.cosine_similarity(
#                 p["embedding"],
#                 emb
#             )

#             if score > best_score:
#                 best_score = score
#                 best_id = pid

#         if best_score >= SIMILARITY_THRESHOLD:
#             return best_id, best_score

#         return None, 0

#     # ---------------------------------------------------
#     def mark_attendance(self, pid, name):

#         now = localtime()

#         if pid in self.last_seen:
#             if (now - self.last_seen[pid]).total_seconds() < 180:
#                 return

#         self.last_seen[pid] = now

#         today = now.date()

#         rec = Attendance.objects.filter(
#             person_id=pid,
#             date=today
#         ).first()

#         if rec is None:
#             Attendance.objects.create(
#                 person_id=pid,
#                 date=today,
#                 entry_time=now
#             )
#             self.last_alert = f"{name} Entry Marked"
#             self.send_phone_notification(f"{name} Entry Marked")

#         elif rec.exit_time is None:
#             rec.exit_time = now
#             rec.save()
#             self.last_alert = f"{name} Exit Marked"
#             self.send_phone_notification(f"{name} Exit Marked")

#         self.alert_sent = False

#     # ---------------------------------------------------
#     def release(self):
#         self.running = False
#         self.cap.release()
#         self.threads_started = False

