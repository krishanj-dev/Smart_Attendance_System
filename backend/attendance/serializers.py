from rest_framework import serializers
from .models import (
    Faculty, Student, Subject, Schedule, Enrollment,
    Attendance, AttendanceSummary, WeeklyReport, AdminUser,
    GeneratedReport
)
from django.contrib.auth import authenticate
from django.utils import timezone
from datetime import datetime

class FacultySerializer(serializers.ModelSerializer):
    class Meta:
        model = Faculty
        fields = '__all__'

class StudentSerializer(serializers.ModelSerializer):
    faculty_name = serializers.ReadOnlyField(source='faculty.name')
    full_name = serializers.ReadOnlyField()
    profile_picture_url = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            'id', 'student_id', 'rfid_id', 'first_name', 'last_name', 
            'email', 'phone', 'gender', 'address', 'profile_pic', 
            'profile_picture_url', 'faculty', 'date_of_birth', 'enrollment_date',
            'is_active', 'faculty_name', 'full_name'
        ]
        read_only_fields = ['enrollment_date']

    faculty = FacultySerializer(read_only=True)

    def to_representation(self, instance):
        try:
            return super().to_representation(instance)
        except Exception as e:
            print(f"Error serializing student {instance.student_id}: {e}")
            raise

    def get_profile_picture_url(self, obj):
        try:
            if obj.profile_pic and obj.profile_pic.name:
                request = self.context.get('request')
                if request is not None:
                    return request.build_absolute_uri(obj.profile_pic.url)
                return obj.profile_pic.url
            return None
        except Exception:
            return None

class StudentCreateSerializer(serializers.ModelSerializer):
    faculty = serializers.CharField()

    class Meta:
        model = Student
        fields = ['student_id', 'rfid_id', 'first_name', 'last_name', 'email', 'phone', 'gender', 'address', 'profile_pic', 'faculty', 'date_of_birth']
        read_only_fields = ['enrollment_date']

    def create(self, validated_data):
        faculty_code = validated_data.pop('faculty')
        try:
            faculty = Faculty.objects.get(code=faculty_code)
            validated_data['faculty'] = faculty
        except Faculty.DoesNotExist:
            raise serializers.ValidationError(f"Faculty with code '{faculty_code}' does not exist.")
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'faculty' in validated_data:
            faculty_code = validated_data.pop('faculty')
            try:
                faculty = Faculty.objects.get(code=faculty_code)
                validated_data['faculty'] = faculty
            except Faculty.DoesNotExist:
                raise serializers.ValidationError(f"Faculty with code '{faculty_code}' does not exist.")
        return super().update(instance, validated_data)

class SubjectSerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(source='faculty.name', read_only=True)
    faculty = FacultySerializer(read_only=True)

    class Meta:
        model = Subject
        fields = '__all__'

class SubjectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = '__all__'

class ScheduleSerializer(serializers.ModelSerializer):
    subject_code = serializers.CharField(source='subject.course_code', read_only=True)
    subject_title = serializers.CharField(source='subject.title', read_only=True)

    class Meta:
        model = Schedule
        fields = '__all__'

class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    subject_code = serializers.CharField(source='subject.course_code', read_only=True)
    subject_title = serializers.CharField(source='subject.title', read_only=True)

    class Meta:
        model = Enrollment
        fields = '__all__'

class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    subject_code = serializers.CharField(source='subject.course_code', read_only=True)
    subject_title = serializers.CharField(source='subject.title', read_only=True)
    date = serializers.SerializerMethodField()
    time = serializers.SerializerMethodField()

    def get_date(self, obj):
        return obj.timestamp.date()

    def get_time(self, obj):
        return obj.timestamp.time()

    class Meta:
        model = Attendance
        fields = '__all__'

class AttendanceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ['student', 'subject', 'status', 'rfid_id', 'marked_by', 'notes']

    def create(self, validated_data):
        # Check if attendance already exists for today
        today = timezone.now().date()
        student = validated_data['student']
        subject = validated_data['subject']

        existing = Attendance.objects.filter(
            student=student,
            subject=subject,
            timestamp__date=today
        ).first()

        if existing:
            raise serializers.ValidationError("Attendance already marked for today")

        return super().create(validated_data)

class AttendanceSummarySerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    subject_code = serializers.CharField(source='subject.course_code', read_only=True)
    subject_title = serializers.CharField(source='subject.title', read_only=True)
    is_eligible = serializers.BooleanField(read_only=True)

    class Meta:
        model = AttendanceSummary
        fields = '__all__'

class WeeklyReportSerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(source='faculty.name', read_only=True)

    class Meta:
        model = WeeklyReport
        fields = '__all__'

class GeneratedReportSerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(read_only=True)
    
    class Meta:
        model = GeneratedReport
        fields = '__all__'

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, data):
        username = data.get('username')
        password = data.get('password')

        print(f"Login attempt: username={username}, password={password}")

        if username and password:
            user = authenticate(username=username, password=password)
            print(f"Authenticate result: {user}")
            if user:
                if user.is_active:
                    data['user'] = user
                else:
                    raise serializers.ValidationError("User account is disabled.")
            else:
                raise serializers.ValidationError("Unable to log in with provided credentials.")
        else:
            raise serializers.ValidationError("Must include username and password.")

        return data

class DashboardStatsSerializer(serializers.Serializer):
    total_students = serializers.IntegerField()
    total_subjects = serializers.IntegerField()
    total_attendance_today = serializers.IntegerField()
    average_attendance_percentage = serializers.FloatField()
    faculty_stats = serializers.DictField()
    attendance_distribution = serializers.DictField()
    recent_attendance = serializers.ListField(child=serializers.DictField())

class SearchResultSerializer(serializers.Serializer):
    type = serializers.CharField()
    id = serializers.IntegerField()
    title = serializers.CharField()
    subtitle = serializers.CharField()
    url = serializers.CharField()

class RFIDAttendanceSerializer(serializers.Serializer):
    rfid_id = serializers.CharField(max_length=20)
    subject_id = serializers.IntegerField()

    def validate_rfid_id(self, value):
        try:
            student = Student.objects.get(rfid_id=value)
        except Student.DoesNotExist:
            raise serializers.ValidationError("Invalid RFID ID")
        return value

    def validate_subject_id(self, value):
        try:
            subject = Subject.objects.get(id=value)
        except Subject.DoesNotExist:
            raise serializers.ValidationError("Invalid subject ID")
        return value

class MarkAttendanceSerializer(serializers.Serializer):
    subject_id = serializers.IntegerField()
    status = serializers.ChoiceField(choices=[('present', 'Present'), ('absent', 'Absent'), ('late', 'Late'), ('excused', 'Excused')])
    rfid_id = serializers.CharField(max_length=20, required=False, allow_blank=True)
    student_id = serializers.CharField(max_length=20, required=False, allow_blank=True)

    def validate(self, data):
        rfid_id = data.get('rfid_id')
        student_id = data.get('student_id')

        if not rfid_id and not student_id:
            raise serializers.ValidationError("Either RFID ID or Student ID must be provided")
            
        return data

