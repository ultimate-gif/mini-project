from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User, StudentProfile, StaffProfile


class UserAdmin(BaseUserAdmin):
    """Define the admin interface for the User model."""
    list_display = ('email', 'first_name', 'last_name', 'user_type', 'is_staff', 'is_active')
    list_filter = ('user_type', 'is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'phone_number')}),
        (_('Permissions'), {
            'fields': ('user_type', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'user_type', 'is_staff', 'is_active'),
        }),
    )
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)
    filter_horizontal = ('groups', 'user_permissions',)


class StudentProfileAdmin(admin.ModelAdmin):
    """Admin interface for StudentProfile model."""
    list_display = ('usn', 'user', 'department', 'semester', 'section')
    list_filter = ('department', 'semester', 'section')
    search_fields = ('usn', 'user__email', 'user__first_name', 'user__last_name')
    raw_id_fields = ('user',)


class StaffProfileAdmin(admin.ModelAdmin):
    """Admin interface for StaffProfile model."""
    list_display = ('employee_id', 'user', 'department', 'position')
    list_filter = ('department', 'position')
    search_fields = ('employee_id', 'user__email', 'user__first_name', 'user__last_name')
    raw_id_fields = ('user',)


# Register models with their respective admin classes
admin.site.register(User, UserAdmin)
admin.site.register(StudentProfile, StudentProfileAdmin)
admin.site.register(StaffProfile, StaffProfileAdmin)
