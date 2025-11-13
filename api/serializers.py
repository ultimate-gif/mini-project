from rest_framework import serializers
from django.contrib.auth import get_user_model
from accounts.models import StudentProfile
from attendance.models import AttendanceRecord, AttendanceSession, Course, Class

User = get_user_model()

class StudentSerializer(serializers.ModelSerializer):
    """Serializer for listing students."""
    id = serializers.IntegerField(source='user.id', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')
    
    class Meta:
        model = StudentProfile
        fields = ('id', 'usn', 'email', 'first_name', 'last_name', 'department', 'semester', 'is_active')


class StudentDetailSerializer(StudentSerializer):
    """Detailed serializer for student with additional fields."""
    class Meta(StudentSerializer.Meta):
        fields = StudentSerializer.Meta.fields + ('date_of_birth', 'address', 'phone_number', 'photo')


class AttendanceSerializer(serializers.ModelSerializer):
    """Serializer for attendance records."""
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    student_usn = serializers.CharField(source='student.usn', read_only=True)
    course_name = serializers.CharField(source='session.course.name', read_only=True)
    date = serializers.DateField(source='session.date', read_only=True)
    
    class Meta:
        model = AttendanceRecord
        fields = ('id', 'student', 'student_name', 'student_usn', 'session', 'course_name', 
                 'date', 'status', 'remarks', 'marked_at')
        read_only_fields = ('marked_at',)


class AttendanceMarkSerializer(serializers.Serializer):
    """Serializer for marking attendance for multiple students."""
    session_id = serializers.PrimaryKeyRelatedField(
        queryset=AttendanceSession.objects.all(),
        required=True
    )
    attendance_data = serializers.ListField(
        child=serializers.DictField(),
        required=True
    )
    
    def validate(self, attrs):
        session = attrs['session_id']
        attendance_data = attrs['attendance_data']
        
        # Validate each attendance record
        for record in attendance_data:
            if 'student_id' not in record or 'status' not in record:
                raise serializers.ValidationError("Each record must contain 'student_id' and 'status'")
            
            if not StudentProfile.objects.filter(id=record['student_id']).exists():
                raise serializers.ValidationError(f"Student with id {record['student_id']} does not exist")
            
            if record['status'] not in ['present', 'absent', 'late', 'excused']:
                raise serializers.ValidationError(
                    f"Invalid status: {record['status']}. Must be one of: present, absent, late, excused"
                )
        
        return attrs
    
    def create(self, validated_data):
        session = validated_data['session_id']
        attendance_data = validated_data['attendance_data']
        records = []
        
        for record in attendance_data:
            student_id = record['student_id']
            status = record['status']
            remarks = record.get('remarks', '')
            
            # Create or update attendance record
            record, created = AttendanceRecord.objects.update_or_create(
                session=session,
                student_id=student_id,
                defaults={
                    'status': status,
                    'remarks': remarks,
                    'marked_by': self.context['request'].user
                }
            )
            records.append(record)
        
        return records


class DashboardStatsSerializer(serializers.Serializer):
    """Serializer for dashboard statistics."""
    total_students = serializers.IntegerField()
    today_attendance = serializers.IntegerField()
    active_courses = serializers.IntegerField()
    upcoming_classes = serializers.IntegerField()


class AttendanceSummarySerializer(serializers.ModelSerializer):
    """Serializer for attendance summary."""
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    student_usn = serializers.CharField(source='student.usn', read_only=True)
    course_name = serializers.CharField(source='session.course.name', read_only=True)
    date = serializers.DateField(source='session.date', read_only=True)
    
    class Meta:
        model = AttendanceRecord
        fields = ('id', 'student_name', 'student_usn', 'course_name', 
                 'date', 'status', 'marked_at')
