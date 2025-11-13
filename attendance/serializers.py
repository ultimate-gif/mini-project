from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Course, Class, AttendanceSession, AttendanceRecord, Notification

User = get_user_model()


class CourseSerializer(serializers.ModelSerializer):
    """Serializer for Course model."""
    class Meta:
        model = Course
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class ClassListSerializer(serializers.ModelSerializer):
    """Serializer for listing classes."""
    course_name = serializers.CharField(source='course.name', read_only=True)
    staff_name = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()

    class Meta:
        model = Class
        fields = ('id', 'course', 'course_name', 'section', 'academic_year', 
                 'semester', 'staff', 'staff_name', 'student_count', 'schedule')
        read_only_fields = ('id', 'course_name', 'staff_name', 'student_count')
    
    def get_staff_name(self, obj):
        return f"{obj.staff.get_full_name()}" if obj.staff else None
    
    def get_student_count(self, obj):
        return obj.students.count()


class ClassDetailSerializer(ClassListSerializer):
    """Detailed serializer for Class model."""
    students = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.filter(user_type='student')
    )
    
    class Meta(ClassListSerializer.Meta):
        fields = ClassListSerializer.Meta.fields + ('students',)


class AttendanceSessionSerializer(serializers.ModelSerializer):
    """Serializer for AttendanceSession model."""
    class_name = serializers.SerializerMethodField()
    attendance_summary = serializers.SerializerMethodField()
    
    class Meta:
        model = AttendanceSession
        fields = ('id', 'class_session', 'class_name', 'date', 'start_time', 
                 'end_time', 'location', 'is_active', 'created_by', 'created_at',
                 'attendance_summary')
        read_only_fields = ('id', 'created_at', 'class_name', 'attendance_summary')
    
    def get_class_name(self, obj):
        return str(obj.class_session)
    
    def get_attendance_summary(self, obj):
        records = obj.attendance_records.all()
        total = records.count()
        present = records.filter(status='present').count()
        return {'present': present, 'total': total}


class AttendanceRecordSerializer(serializers.ModelSerializer):
    """Serializer for AttendanceRecord model."""
    student_name = serializers.SerializerMethodField()
    usn = serializers.SerializerMethodField()
    
    class Meta:
        model = AttendanceRecord
        fields = ('id', 'session', 'student', 'student_name', 'usn', 'status', 
                 'marked_at', 'marked_by', 'method', 'notes')
        read_only_fields = ('id', 'marked_at', 'marked_by', 'student_name', 'usn')
    
    def get_student_name(self, obj):
        return f"{obj.student.get_full_name()}"
    
    def get_usn(self, obj):
        if hasattr(obj.student, 'student_profile'):
            return obj.student.student_profile.usn
        return None


class AttendanceMarkSerializer(serializers.ModelSerializer):
    """Serializer for marking attendance."""
    class Meta:
        model = AttendanceRecord
        fields = ('student', 'status', 'notes')


class BulkAttendanceMarkSerializer(serializers.Serializer):
    """Serializer for bulk marking attendance."""
    attendance = AttendanceMarkSerializer(many=True)
    
    def create(self, validated_data):
        session_id = self.context['session_id']
        marked_by = self.context['request'].user
        
        records = []
        for item in validated_data['attendance']:
            record = AttendanceRecord(
                session_id=session_id,
                marked_by=marked_by,
                **item
            )
            records.append(record)
        
        return AttendanceRecord.objects.bulk_create(records)


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model."""
    class Meta:
        model = Notification
        fields = ('id', 'title', 'message', 'is_read', 'notification_type', 
                 'related_model', 'related_id', 'created_at')
        read_only_fields = ('id', 'created_at')


class FaceRecognitionSerializer(serializers.Serializer):
    """Serializer for face recognition data."""
    image = serializers.ImageField()
    session_id = serializers.IntegerField(required=False)
    
    def validate_session_id(self, value):
        try:
            return AttendanceSession.objects.get(id=value, is_active=True)
        except AttendanceSession.DoesNotExist:
            raise serializers.ValidationError("Invalid or inactive session ID")


class StudentAttendanceReportSerializer(serializers.Serializer):
    """Serializer for student attendance report."""
    date = serializers.DateField()
    status = serializers.CharField()
    class_name = serializers.CharField()
    
    def to_representation(self, instance):
        return {
            'date': instance['date'].strftime('%Y-%m-%d'),
            'status': instance['status'],
            'class_name': instance['class_name']
        }
