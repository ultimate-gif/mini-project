from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'students', views.StudentViewSet, basename='student')
router.register(r'attendance', views.AttendanceViewSet, basename='attendance')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
    
    # Additional API endpoints
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('attendance/summary/', views.AttendanceSummaryView.as_view(), name='attendance-summary'),
]
