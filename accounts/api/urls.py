from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    # User endpoints
    path('', views.UserViewSet.as_view({'get': 'me'}), name='user-me'),
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    
    # Password reset endpoints
    path('password/change/', views.ChangePasswordView.as_view(), name='change-password'),
    path('password/reset/', include('django_rest_passwordreset.urls', namespace='password_reset')),
]
