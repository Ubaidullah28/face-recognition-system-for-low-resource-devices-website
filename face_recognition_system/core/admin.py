from django.contrib import admin
from .models import Person, Attendance, UnknownFace

admin.site.register(Person)
admin.site.register(Attendance)
admin.site.register(UnknownFace)