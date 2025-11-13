import os
import face_recognition
import numpy as np
from datetime import datetime, time
from django.db.models import Count, Q, F, Case, When, Value, BooleanField
from django.utils import timezone
from rest_framework import viewsets, status, permissions, generics, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend

from accounts.models import User, StudentProfile
from .models import (
    Course, Class, AttendanceSession, 
    AttendanceRecord, Notification
)
from .serializers import (
    CourseSerializer, ClassListSerializer, ClassDetailSerializer,
    AttendanceSessionSerializer, AttendanceRecordSerializer,
    BulkAttendanceMarkSerializer, NotificationSerializer,
    FaceRecognitionSerializer, StudentAttendanceReportSerializer
)

# Course Views
class CourseViewSet(viewsets.ModelViewSet):
    """API endpoint for managing courses."""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['department', 'semester', 'is_active']
    search_fields = ['code', 'name', 'description']
    ordering_fields = ['code', 'name', 'semester']
    
    def get_permissions(self):
        """
        Only admin users can create, update, or delete courses.
        All authenticated users can view courses.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticated()]


# Class Views
class ClassViewSet(viewsets.ModelViewSet):
    """API endpoint for managing classes."""
    queryset = Class.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['course', 'academic_year', 'semester', 'staff']
    search_fields = ['course__code', 'course__name', 'section']
    ordering_fields = ['course__code', 'section', 'academic_year']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ClassListSerializer
        return ClassDetailSerializer
    
    def get_permissions(self):
        """
        Only admin users can create, update, or delete classes.
        Staff can view their own classes.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        
        user = self.request.user
        if user.is_staff and not user.is_superuser:
            # Staff can only view their own classes
            self.queryset = self.queryset.filter(staff=user)
            
        return [IsAuthenticated()]


# Attendance Session Views
class AttendanceSessionViewSet(viewsets.ModelViewSet):
    """API endpoint for managing attendance sessions."""
    serializer_class = AttendanceSessionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['class_session', 'date', 'is_active']
    search_fields = ['location', 'class_session__course__code']
    
    def get_queryset(self):
        user = self.request.user
        queryset = AttendanceSession.objects.select_related(
            'class_session', 'class_session__course', 'created_by'
        )
        
        # Filter by class ID if provided
        class_id = self.request.query_params.get('class_id')
        if class_id:
            queryset = queryset.filter(class_session_id=class_id)
        
        # Filter by date range if provided
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date and end_date:
            queryset = queryset.filter(date__range=[start_date, end_date])
        
        # For staff, only show their own classes
        if user.user_type == 'staff':
            queryset = queryset.filter(class_session__staff=user)
        # For students, only show their enrolled classes
        elif user.user_type == 'student':
            queryset = queryset.filter(class_session__students=user)
        
        return queryset.order_by('-date', '-start_time')
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['get'])
    def attendance(self, request, pk=None):
        """Get attendance records for a specific session."""
        session = self.get_object()
        records = session.attendance_records.select_related('student', 'marked_by')
        serializer = AttendanceRecordSerializer(records, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_attendance(self, request, pk=None):
        """Mark attendance for multiple students in a session."""
        session = self.get_object()
        
        # Check if session is active
        if not session.is_active:
            return Response(
                {'error': 'This attendance session is not active'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = BulkAttendanceMarkSerializer(
            data=request.data,
            context={'request': request, 'session_id': session.id}
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'message': 'Attendance marked successfully'},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def face_recognition(self, request):
        """Mark attendance using face recognition."""
        serializer = FaceRecognitionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        image = serializer.validated_data['image']
        session = serializer.validated_data.get('session_id')
        
        # Process the image with face_recognition
        try:
            # Load the uploaded image
            img = face_recognition.load_image_file(image)
            face_locations = face_recognition.face_locations(img)
            
            if not face_locations:
                return Response(
                    {'error': 'No faces detected in the image'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get face encodings
            face_encodings = face_recognition.face_encodings(img, face_locations)
            
            # Find matching students
            matched_students = set()
            for encoding in face_encodings:
                # Compare with all student face encodings in the database
                students = StudentProfile.objects.exclude(face_encoding__isnull=True)
                
                for student in students:
                    if not student.face_encoding:
                        continue
                        
                    # Convert binary data back to numpy array
                    saved_encoding = np.frombuffer(student.face_encoding, dtype=np.float64)
                    
                    # Compare faces
                    match = face_recognition.compare_faces(
                        [saved_encoding], 
                        encoding,
                        tolerance=0.6
                    )[0]
                    
                    if match:
                        matched_students.add(student.user)
            
            # If session is provided, mark attendance
            if session and matched_students:
                records = []
                for student in matched_students:
                    record = AttendanceRecord(
                        session=session,
                        student=student,
                        status='present',
                        marked_by=request.user,
                        method='facial_recognition'
                    )
                    records.append(record)
                
                # Bulk create attendance records
                AttendanceRecord.objects.bulk_create(
                    records,
                    ignore_conflicts=True
                )
            
            # Return matched students
            student_data = [
                {
                    'id': student.id,
                    'email': student.email,
                    'name': student.get_full_name(),
                    'usn': student.student_profile.usn if hasattr(student, 'student_profile') else None
                }
                for student in matched_students
            ]
            
            return Response({
                'message': f'Found {len(matched_students)} matching students',
                'students': student_data
            })
            
        except Exception as e:
            return Response(
                {'error': f'Error processing image: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# Attendance Record Views
class AttendanceRecordViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for viewing attendance records."""
    serializer_class = AttendanceRecordSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['session', 'student', 'status', 'method']
    search_fields = ['student__email', 'student__first_name', 'student__last_name']
    
    def get_queryset(self):
        user = self.request.user
        queryset = AttendanceRecord.objects.select_related(
            'session', 'session__class_session', 'student', 'marked_by'
        )
        
        # Filter by date range if provided
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date and end_date:
            queryset = queryset.filter(
                session__date__range=[start_date, end_date]
            )
        
        # For staff, only show records for their classes
        if user.user_type == 'staff':
            queryset = queryset.filter(session__class_session__staff=user)
        # For students, only show their own records
        elif user.user_type == 'student':
            queryset = queryset.filter(student=user)
        
        return queryset.order_by('-session__date', '-marked_at')
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get attendance summary for the current user or specified student."""
        user = request.user
        student_id = request.query_params.get('student_id')
        
        # If user is staff and student_id is provided, get that student's attendance
        if user.user_type == 'staff' and student_id:
            try:
                student = User.objects.get(id=student_id, user_type='student')
            except User.DoesNotExist:
                return Response(
                    {'error': 'Student not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            student = user
        
        # Get all classes the student is enrolled in
        classes = Class.objects.filter(students=student)
        
        # Calculate attendance statistics
        summary = []
        for class_obj in classes:
            total_sessions = AttendanceSession.objects.filter(
                class_session=class_obj,
                date__lte=timezone.now().date()
            ).count()
            
            if total_sessions == 0:
                continue
            
            attended_sessions = AttendanceRecord.objects.filter(
                student=student,
                session__class_session=class_obj,
                status='present'
            ).count()
            
            attendance_percentage = (attended_sessions / total_sessions) * 100
            
            summary.append({
                'class_id': class_obj.id,
                'course_code': class_obj.course.code,
                'course_name': class_obj.course.name,
                'section': class_obj.section,
                'total_sessions': total_sessions,
                'attended_sessions': attended_sessions,
                'attendance_percentage': round(attendance_percentage, 2)
            })
        
        return Response(summary)
    
    @action(detail=False, methods=['get'])
    def report(self, request):
        """Generate attendance report for a student."""
        user = request.user
        student_id = request.query_params.get('student_id')
        
        # If user is staff and student_id is provided, get that student's report
        if user.user_type == 'staff' and student_id:
            try:
                student = User.objects.get(id=student_id, user_type='student')
            except User.DoesNotExist:
                return Response(
                    {'error': 'Student not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            student = user
        
        # Get all attendance records for the student
        records = AttendanceRecord.objects.filter(
            student=student
        ).select_related('session', 'session__class_session__course')
        
        # Apply date filters if provided
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        if start_date and end_date:
            records = records.filter(
                session__date__range=[start_date, end_date]
            )
        
        # Format the report data
        report_data = []
        for record in records:
            report_data.append({
                'date': record.session.date,
                'status': record.get_status_display(),
                'class_name': f"{record.session.class_session.course.code} - {record.session.class_session.section}",
                'marked_at': record.marked_at,
                'method': record.get_method_display()
            })
        
        # Sort by date (newest first)
        report_data.sort(key=lambda x: x['date'], reverse=True)
        
        return Response(report_data)


# Notification Views
class NotificationViewSet(viewsets.ModelViewSet):
    """API endpoint for managing notifications."""
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')
    
    def get_permissions(self):
        """Only allow users to view and modify their own notifications."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get the count of unread notifications."""
        count = self.get_queryset().filter(is_read=False).count()
        return Response({'unread_count': count})
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark a notification as read."""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({'status': 'notification marked as read'})
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read."""
        updated = self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({'status': f'marked {updated} notifications as read'})
