"""
URL configuration for face_recognition_system project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from core import views

from recognition.views import video_feed

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('add-admin/', views.add_admin, name='add_admin'),
    path('confirm-password/', views.confirm_password, name='confirm_password'),
    path('register/', views.register_person, name='register_person'),
    path('api/register/', views.register_api, name='register_api'),
    path('attendance/', views.attendance_page, name='attendance_page'),
    path('unknown/', views.unknown_faces, name='unknown_faces'),
    path('video/', video_feed, name='video_feed'),
    path('live/', views.live_tracking_simple, name='live_tracking_simple'),  # 🔥 PRIMARY: Laptop + Phone Camera
    path('phone-camera/', views.phone_camera_stream, name='phone_camera_stream'),  # 🔥 Phone camera streaming page
    path('', include('recognition.urls')),
]
