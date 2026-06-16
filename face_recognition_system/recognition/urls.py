from django.urls import path
from . import views

urlpatterns = [

    path("live/", views.live_page, name="live"),
    path("video", views.video_feed, name="video"),
    path("alert", views.get_alert, name="alert"),
    path("stop-camera", views.stop_camera, name="stop_camera"),

#for phone live tracking

    path("phone-live/", views.phone_live_page, name="phone_live"),
    path("phone-video", views.phone_video_feed, name="phone_video"),
    path("phone-alert", views.phone_get_alert, name="phone_alert"),
    path("stop-phone-camera", views.stop_phone_camera, name="stop_phone_camera"),
]

