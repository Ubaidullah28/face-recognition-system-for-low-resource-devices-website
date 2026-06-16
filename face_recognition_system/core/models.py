from django.db import models

class Person(models.Model):
    ROLE_CHOICES = (
        ('employee', 'Employee'),
        ('student', 'Student'),
        ('staff', 'Staff'),
    )
    reg_no = models.CharField(max_length=50, null=False, unique=True)
    full_name = models.CharField(max_length=200)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES)
    gender = models.CharField(max_length=20, blank=True)
    image = models.ImageField(upload_to='persons/')
    embedding = models.BinaryField()  # Store float32 bytes
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.reg_no} - {self.full_name}"


class Attendance(models.Model):
    person = models.ForeignKey(Person, on_delete=models.CASCADE)
    date = models.DateField()
    entry_time = models.DateTimeField(null=True, blank=True)
    exit_time = models.DateTimeField(null=True, blank=True)
    break_start = models.DateTimeField(null=True, blank=True)
    break_end = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.person.full_name} - {self.date}"


class UnknownFace(models.Model):
    image = models.ImageField(upload_to='unknown/')
    detected_at = models.DateTimeField(auto_now_add=True)