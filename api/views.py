from rest_framework import viewsets, status, permissions, generics
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from django.db.models import Count, Q, F, Case, When, Value, BooleanField, DateField
from django.utils import timezone
from datetime import date, timedelta

from accounts.models import User, StudentProfile
from attendance.models import AttendanceSession, AttendanceRecord, Course, Class
from .serializers import (
    StudentSerializer, StudentDetailSerializer,
    AttendanceSerializer, AttendanceMarkSerializer,
    DashboardStatsSerializer, AttendanceSummarySerializer
)

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class StudentViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing students.
    """
    queryset = StudentProfile.objects.select_related('user').all()
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardResultsSetPagination
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return StudentDetailSerializer
        return StudentSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filtering
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(usn__iexact=search) |
                Q(department__iexact=search)
            )
            
        return queryset.order_by('user__first_name', 'user__last_name')
    
    @action(detail=True, methods=['get'])
    def attendance(self, request, pk=None):
        """Get attendance records for a specific student."""
        student = self.get_object()
        attendance_records = AttendanceRecord.objects.filter(student=student)
        
        # Apply filters if provided
        course_id = request.query_params.get('course_id')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if course_id:
            attendance_records = attendance_records.filter(session__course__id=course_id)
        if start_date:
            attendance_records = attendance_records.filter(session__date__gte=start_date)
        if end_date:
            attendance_records = attendance_records.filter(session__date__lte=end_date)
            
        serializer = AttendanceSerializer(attendance_records, many=True)
        return Response(serializer.data)


class AttendanceViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing attendance.
    """
    queryset = AttendanceRecord.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def mark(self, request):
        """Mark attendance for multiple students."""
        serializer = AttendanceMarkSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            attendance_records = serializer.save()
            return Response({
                'message': f'Attendance marked for {len(attendance_records)} students',
                'records': AttendanceSerializer(attendance_records, many=True).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's attendance records."""
        today = timezone.now().date()
        records = self.queryset.filter(session__date=today)
        
        # Apply filters
        course_id = request.query_params.get('course_id')
        if course_id:
            records = records.filter(session__course__id=course_id)
            
        serializer = self.get_serializer(records, many=True)
        return Response(serializer.data)


class DashboardView(generics.RetrieveAPIView):
    """
    API endpoint for dashboard statistics.
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        # Get today's date
        today = timezone.now().date()
        
        # Get total students
        total_students = StudentProfile.objects.count()
        
        # Get today's attendance
        today_attendance = AttendanceRecord.objects.filter(
            session__date=today
        ).count()
        
        # Get active courses
        active_courses = Course.objects.filter(is_active=True).count()
        
        # Get upcoming classes (next 7 days)
        upcoming_classes = Class.objects.filter(
            schedule__date__gte=today,
            schedule__date__lte=today + timedelta(days=7)
        ).count()
        
        data = {
            'total_students': total_students,
            'today_attendance': today_attendance,
            'active_courses': active_courses,
            'upcoming_classes': upcoming_classes,
        }
        
        serializer = DashboardStatsSerializer(data)
        return Response(serializer.data)


class AttendanceSummaryView(generics.ListAPIView):
    """
    API endpoint for attendance summary.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = AttendanceSummarySerializer
    
    def get_queryset(self):
        queryset = AttendanceRecord.objects.all()
        
        # Apply filters
        student_id = self.request.query_params.get('student_id')
        course_id = self.request.query_params.get('course_id')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if student_id:
            queryset = queryset.filter(student_id=student_id)
        if course_id:
            queryset = queryset.filter(session__course_id=course_id)
        if start_date:
            queryset = queryset.filter(session__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(session__date__lte=end_date)
            
        return queryset
    
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        
        # Calculate summary
        total = queryset.count()
        present = queryset.filter(status='present').count()
        absent = queryset.filter(status='absent').count()
        late = queryset.filter(status='late').count()
        excused = queryset.filter(status='excused').count()
        
        # Calculate percentage
        percentage = (present / total * 100) if total > 0 else 0
        
        data = {
            'total': total,
            'present': present,
            'absent': absent,
            'late': late,
            'excused': excused,
            'attendance_percentage': round(percentage, 2),
            'records': self.get_serializer(queryset, many=True).data
        }
        
        return Response(data)
