# views.py

from django.shortcuts import render
from django.http import StreamingHttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from .camera import Camera
import threading
import time

cam = None
# cam = Camera(0)   # preload on server start
lock = threading.Lock()


def get_cam():
    global cam
    with lock:
        if cam is None:
            cam = Camera(0)
        return cam
    # cam.start()
    # return cam


@login_required(login_url='/login/')
def live_page(request):
    return render(request, "live_tracking_simple.html")


def gen():
    while True:
        frame = get_cam().get_frame()

        if frame is None:
            time.sleep(0.01)
            continue

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            frame +
            b'\r\n'
        )


@login_required(login_url='/login/')
def video_feed(request):
    return StreamingHttpResponse(
        gen(),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )


@login_required(login_url='/login/')
def get_alert(request):
    c = get_cam()

    if c.last_alert and not c.alert_sent:
        c.alert_sent = True
        return JsonResponse({
            "message": c.last_alert
        })

    return JsonResponse({
        "message": None
    })


@login_required(login_url='/login/')
def stop_camera(request):
    global cam

    with lock:
        if cam:
            cam.release()
            cam = None

    return JsonResponse({"status": "ok"})




phone_cam = None
phone_lock = threading.Lock()


def get_phone_cam():
    global phone_cam

    with phone_lock:
        if phone_cam is None:
            phone_cam = Camera(1)   # DroidCam index
        return phone_cam


@login_required(login_url='/login/')
def phone_live_page(request):
    return render(request, "phone_live_tracking.html")


def gen_phone():
    while True:
        frame = get_phone_cam().get_frame()

        if frame is None:
            time.sleep(0.01)
            continue

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            frame +
            b'\r\n'
        )


@login_required(login_url='/login/')
def phone_video_feed(request):
    return StreamingHttpResponse(
        gen_phone(),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )


@login_required(login_url='/login/')
def stop_phone_camera(request):
    global phone_cam

    with phone_lock:
        if phone_cam:
            phone_cam.release()
            phone_cam = None

    return JsonResponse({"status": "ok"})




@login_required(login_url='/login/')
def phone_get_alert(request):
    c = get_phone_cam()

    if c.last_alert and not c.alert_sent:
        c.alert_sent = True
        return JsonResponse({
            "message": c.last_alert
        })

    return JsonResponse({
        "message": None
    })
