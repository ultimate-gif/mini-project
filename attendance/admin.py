from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import Course, Class, AttendanceSession, AttendanceRecord, Notification


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Admin interface for Course model."""
    list_display = ('code', 'name', 'department', 'semester', 'credits', 'is_active')
    list_filter = ('department', 'semester', 'is_active')
    search_fields = ('code', 'name', 'description')
    list_editable = ('is_active',)


class AttendanceRecordInline(admin.TabularInline):
    """Inline admin for AttendanceRecord in AttendanceSession."""
    model = AttendanceRecord
    extra = 0
    readonly_fields = ('marked_at', 'marked_by')
    fields = ('student', 'status', 'marked_at', 'marked_by', 'method', 'notes')
    raw_id_fields = ('student', 'marked_by')

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    """Admin interface for AttendanceSession model."""
    list_display = ('id', 'class_session_display', 'date', 'start_time', 'end_time', 
                   'location', 'is_active', 'created_by_display', 'attendance_summary')
    list_filter = ('date', 'is_active', 'class_session__course__department')
    search_fields = ('class_session__course__code', 'class_session__section', 'location')
    list_editable = ('is_active',)
    inlines = [AttendanceRecordInline]
    raw_id_fields = ('class_session', 'created_by')
    
    def class_session_display(self, obj):
        url = reverse('admin:attendance_class_change', args=[obj.class_session.id])
        return mark_safe(f'<a href="{url}">{obj.class_session}</a>')
    class_session_display.short_description = 'Class Session'
    
    def created_by_display(self, obj):
        if obj.created_by:
            url = reverse('admin:accounts_user_change', args=[obj.created_by.id])
            return mark_safe(f'<a href="{url}">{obj.created_by.get_full_name() or obj.created_by.email}</a>')
        return 'System'
    created_by_display.short_description = 'Created By'
    
    def attendance_summary(self, obj):
        total = obj.attendance_records.count()
        present = obj.attendance_records.filter(status='present').count()
        return f"{present}/{total}"
    attendance_summary.short_description = 'Present/Total'


class AttendanceSessionInline(admin.TabularInline):
    """Inline admin for AttendanceSession in Class."""
    model = AttendanceSession
    extra = 0
    show_change_link = True
    fields = ('date', 'start_time', 'end_time', 'location', 'is_active')
    readonly_fields = ('created_at',)


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    """Admin interface for Class model."""
    list_display = ('course', 'section', 'academic_year', 'semester', 'staff_display', 'student_count')
    list_filter = ('academic_year', 'semester', 'course__department')
    search_fields = ('course__code', 'course__name', 'section', 'staff__email')
    raw_id_fields = ('course', 'staff', 'students')
    filter_horizontal = ('students',)
    inlines = [AttendanceSessionInline]
    
    def staff_display(self, obj):
        if obj.staff:
            url = reverse('admin:accounts_user_change', args=[obj.staff.id])
            return mark_safe(f'<a href="{url}">{obj.staff.get_full_name() or obj.staff.email}</a>')
        return 'Not Assigned'
    staff_display.short_description = 'Staff'
    
    def student_count(self, obj):
        return obj.students.count()
    student_count.short_description = 'Students'


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    """Admin interface for AttendanceRecord model."""
    list_display = ('student_display', 'session_display', 'status', 'marked_at_display', 'method')
    list_filter = ('status', 'method', 'session__date')
    search_fields = ('student__email', 'student__first_name', 'student__last_name', 
                    'session__class_session__course__code')
    readonly_fields = ('marked_at', 'marked_by')
    raw_id_fields = ('session', 'student', 'marked_by')
    
    def student_display(self, obj):
        url = reverse('admin:accounts_user_change', args=[obj.student.id])
        return mark_safe(f'<a href="{url}">{obj.student.get_full_name() or obj.student.email}</a>')
    student_display.short_description = 'Student'
    
    def session_display(self, obj):
        url = reverse('admin:attendance_attendancesession_change', args=[obj.session.id])
        return mark_safe(f'<a href="{url}">{obj.session}</a>')
    session_display.short_description = 'Session'
    
    def marked_at_display(self, obj):
        return obj.marked_at.strftime('%b %d, %Y %I:%M %p')
    marked_at_display.short_description = 'Marked At'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin interface for Notification model."""
    list_display = ('title', 'user_display', 'notification_type', 'is_read', 'created_at_display')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('title', 'message', 'user__email')
    list_editable = ('is_read',)
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)
    
    def user_display(self, obj):
        url = reverse('admin:accounts_user_change', args=[obj.user.id])
        return mark_safe(f'<a href="{url}">{obj.user.email}</a>')
    user_display.short_description = 'User'
    
    def created_at_display(self, obj):
        return obj.created_at.strftime('%b %d, %Y %I:%M %p')
    created_at_display.short_description = 'Created At'
