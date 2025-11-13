from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'courses', views.CourseViewSet, basename='course')
router.register(r'classes', views.ClassViewSet, basename='class')
router.register(r'attendance-sessions', views.AttendanceSessionViewSet, basename='attendance-session')
router.register(r'attendance-records', views.AttendanceRecordViewSet, basename='attendance-record')
router.register(r'notifications', views.NotificationViewSet, basename='notification')

urlpatterns = [
    path('', include(router.urls)),
    
    # Face recognition endpoint
    path(
        'face-recognition/', 
        views.AttendanceSessionViewSet.as_view({'post': 'face_recognition'}),
        name='face-recognition'
    ),
    
    # Attendance summary for a student
    path(
        'attendance/summary/', 
        views.AttendanceRecordViewSet.as_view({'get': 'summary'}),
        name='attendance-summary'
    ),
    
    # Attendance report for a student
    path(
        'attendance/report/', 
        views.AttendanceRecordViewSet.as_view({'get': 'report'}),
        name='attendance-report'
    ),
    
    # Mark all notifications as read
    path(
        'notifications/mark-all-read/', 
        views.NotificationViewSet.as_view({'post': 'mark_all_read'}),
        name='mark-all-notifications-read'
    ),
    
    # Get unread notifications count
    path(
        'notifications/unread-count/', 
        views.NotificationViewSet.as_view({'get': 'unread_count'}),
        name='unread-notifications-count'
    ),
    
    # Mark a notification as read
    path(
        'notifications/<int:pk>/mark-as-read/', 
        views.NotificationViewSet.as_view({'post': 'mark_as_read'}),
        name='mark-notification-read'
    ),
]
