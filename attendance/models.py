from django.db import models
from django.conf import settings
from django.utils import timezone

class Course(models.Model):
    """Represents a course offered by the college."""
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    credits = models.PositiveSmallIntegerField()
    department = models.CharField(max_length=100)
    semester = models.PositiveSmallIntegerField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class Class(models.Model):
    """Represents a class/section for a course."""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='classes')
    staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        limit_choices_to={'user_type': 'staff'},
        related_name='teaching_classes'
    )
    section = models.CharField(max_length=5)
    academic_year = models.CharField(max_length=9)  # e.g., "2023-2024"
    semester = models.PositiveSmallIntegerField()
    students = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        limit_choices_to={'user_type': 'student'},
        related_name='enrolled_classes'
    )
    schedule = models.JSONField(help_text="Class schedule in JSON format")
    
    class Meta:
        verbose_name_plural = 'Classes'
        unique_together = ('course', 'section', 'academic_year')
    
    def __str__(self):
        return f"{self.course.code} - Section {self.section} ({self.academic_year})"


class AttendanceSession(models.Model):
    """Represents an attendance session for a class."""
    class_session = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='attendance_sessions')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    location = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_sessions'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date', '-start_time']
        unique_together = ('class_session', 'date', 'start_time')
    
    def __str__(self):
        return f"{self.class_session} - {self.date} {self.start_time}"


class AttendanceRecord(models.Model):
    """Records student attendance for a session."""
    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name='attendance_records')
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'},
        related_name='attendance_records'
    )
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='present')
    marked_at = models.DateTimeField(auto_now_add=True)
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='marked_attendances'
    )
    method = models.CharField(max_length=20, choices=[
        ('manual', 'Manual'),
        ('facial_recognition', 'Facial Recognition'),
        ('qr_code', 'QR Code'),
    ], default='manual')
    notes = models.TextField(blank=True)
    
    class Meta:
        unique_together = ('session', 'student')
        ordering = ['-marked_at']
    
    def __str__(self):
        return f"{self.student} - {self.session} ({self.get_status_display()})"


class Notification(models.Model):
    """System notifications for users."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    notification_type = models.CharField(max_length=50, choices=[
        ('attendance', 'Attendance'),
        ('system', 'System'),
        ('announcement', 'Announcement'),
    ])
    related_model = models.CharField(max_length=50, blank=True)
    related_id = models.PositiveIntegerField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.email}"
