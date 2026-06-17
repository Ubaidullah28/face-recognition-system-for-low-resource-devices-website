from django.shortcuts import render, redirect
from .models import Person, Attendance, UnknownFace
from core.models import Person
from recognition.face_engine import FaceEngine
import numpy as np
import cv2
import base64
import json
from django.http import JsonResponse
from django.core.files.base import ContentFile
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User

SIMILARITY_THRESHOLD = 0.6


face_engine = FaceEngine()

def is_duplicate_face(new_embedding):
    people = Person.objects.all()

    for person in people:

        existing_embedding = np.frombuffer(person.embedding, dtype=np.float32)

        similarity = face_engine.cosine_similarity(existing_embedding, new_embedding)

        if similarity > SIMILARITY_THRESHOLD:
            return True, person

    return False, None


def staff_required(user):
    return bool(user and user.is_authenticated and user.is_staff)


def login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('dashboard')

    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('dashboard')
        error = 'Invalid username or password, or account is not an admin.'

    return render(request, 'login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required(login_url='/login/')
@user_passes_test(staff_required, login_url='/login/')
def add_admin(request):
    error = None
    success = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if not username or not password:
            error = 'Username and password are required.'
        elif password != confirm_password:
            error = 'Passwords do not match.'
        elif User.objects.filter(username=username).exists():
            error = 'Username already exists.'
        else:
            User.objects.create_user(username=username, password=password, is_staff=True)
            success = 'New admin created successfully.'

    return render(request, 'add_admin.html', {'error': error, 'success': success})


@login_required(login_url='/login/')
def confirm_password(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'POST required'})

    try:
        data = json.loads(request.body)
        password = data.get('password')
        if request.user.check_password(password):
            return JsonResponse({'status': 'success'})
        return JsonResponse({'status': 'error', 'message': 'Password incorrect'})
    except Exception:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'})


@login_required(login_url='/login/')
def register_person(request):

    if request.method == "POST":

        reg_no = request.POST.get("reg_no")
        name = request.POST.get("name")
        role = request.POST.get("role")

        if not reg_no or not name:
            return render(
                request,
                "register_person.html",
                {"error": "Registration number and name are required"}
            )

        if Person.objects.filter(reg_no=reg_no).exists():
            return render(
                request,
                "register_person.html",
                {"error": "Registration number already exists"}
            )

        uploaded_image = request.FILES.get("image")

        frame = None

        # -------- CASE 1: IMAGE UPLOAD --------
        if uploaded_image:

            img_bytes = uploaded_image.read()
            np_img = np.frombuffer(img_bytes, np.uint8)
            frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

        # -------- CASE 2: NO IMAGE --------
        if frame is None:

            return render(
                request,
                "register_person.html",
                {"error": "Upload image OR capture from camera"}
            )

        embedding, bbox = face_engine.get_embedding(frame)

        # 🔴 Duplicate face check
        is_dup, matched_person = is_duplicate_face(embedding)

        if is_dup:
            return render(
                request,
                "register_person.html",
                {
                    "error": f"Face already registered as {matched_person.full_name} ({matched_person.reg_no})"
                }
            )

        if embedding is None:

            return render(
                request,
                "register_person.html",
                {"error": "Face not detected"}
            )

        Person.objects.create(
            reg_no=reg_no,
            full_name=name,
            role=role,
            image=uploaded_image,
            embedding=embedding.astype(np.float32).tobytes()
        )

        # return redirect("/")
        return render(
            request,
            "register_person.html",
            {"success": "User registered successfully"}
        )

    return render(request, "register_person.html")





@login_required(login_url='/login/')
def register_api(request):

    if request.method != "POST":
        return JsonResponse({"status":"error","message":"POST required"})

    try:
        data = json.loads(request.body)
    except:
        return JsonResponse({"status":"error","message":"Invalid JSON"})

    # safer extraction
    reg_no = data.get("reg_no")
    name = data.get("name")
    role = data.get("role")
    images = data.get("images", [])

    if not reg_no or not name:
        return JsonResponse({
            "status":"error",
            "message":"Registration number and name required"
        })

    # 🔴 Check duplicate reg number (KEEP THIS)
    if Person.objects.filter(reg_no=reg_no).exists():
        return JsonResponse({
            "status":"error",
            "message":"Registration number already exists"
        })

    embeddings = []
    first_image = None

    for img in images:

        img = img.split(",")[1]
        img_bytes = base64.b64decode(img)

        np_img = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

        faces = face_engine.detect(frame)

        if not faces:
            continue

        faces.sort(key=lambda f: float(f.det_score), reverse=True)

        face = faces[0]

        embeddings.append(face.normed_embedding)

        # save first valid image
        if first_image is None:
            first_image = img_bytes


    if len(embeddings) < 2:
        return JsonResponse({
            "status":"error",
            "message":"Face not detected. Please face the camera."
        })

    # ✅ FINAL EMBEDDING
    final_embedding = np.mean(embeddings, axis=0)

    # ✅ 🔴 NEW: DUPLICATE FACE CHECK
    is_dup, matched_person = is_duplicate_face(final_embedding)

    if is_dup:
        return JsonResponse({
            "status": "error",
            "message": f"Face already registered as {matched_person.full_name} ({matched_person.reg_no})"
        })

    # convert embedding to bytes
    embedding_bytes = final_embedding.astype(np.float32).tobytes()

    # save image to media/persons
    image_file = ContentFile(first_image, name=f"{reg_no}.jpg")

    Person.objects.create(
        reg_no=reg_no,
        full_name=name,
        role=role,
        image=image_file,
        embedding=embedding_bytes
    )

    return JsonResponse({
        "status":"success",
        "message":"User registered successfully"
    })



@login_required(login_url='/login/')
def dashboard(request):

    people = Person.objects.count()

    attendance = Attendance.objects.count()

    unknown = UnknownFace.objects.count()

    return render(request,"dashboard.html",{
        "people":people,
        "attendance":attendance,
        "unknown":unknown
    })


@login_required(login_url='/login/')
def attendance_page(request):

    data = Attendance.objects.all().order_by("-date")

    return render(request,"attendance.html",{
        "attendance":data
    })


@login_required(login_url='/login/')
def unknown_faces(request):

    data = UnknownFace.objects.all().order_by("-detected_at")

    return render(request,"unknown_faces.html",{
        "unknown":data
    })


@login_required(login_url='/login/')
def delete_unknown_face(request, id):
    """Delete an unknown face by ID"""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'POST required'})
    
    try:
        unknown = UnknownFace.objects.get(id=id)
        unknown.delete()
        return JsonResponse({'status': 'success', 'message': 'Unknown face deleted successfully'})
    except UnknownFace.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Unknown face not found'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


@login_required(login_url='/login/')
def phone_camera_stream(request):
    """🔥 NEW: Phone camera streaming page"""
    return render(request,"phone_camera_stream.html")


@login_required(login_url='/login/')
def live_tracking_simple(request):
    """🔥 SIMPLIFIED: Live tracking with laptop camera only"""
    return render(request,"live_tracking_simple.html")