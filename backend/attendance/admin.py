from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from .models import Faculty, Student, Subject, Schedule, Attendance, Enrollment, AttendanceSummary, WeeklyReport

@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'description')
    search_fields = ('name', 'code')
    ordering = ('name',)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'full_name', 'rfid_id', 'faculty', 'email', 'phone')
    list_filter = ('faculty', 'gender')
    search_fields = ('student_id', 'first_name', 'last_name', 'rfid_id', 'email')
    ordering = ('student_id',)
    readonly_fields = ('profile_pic_preview',)

    def profile_pic_preview(self, obj):
        if obj.profile_pic:
            return f'<img src="{obj.profile_pic.url}" width="50" height="50" />'
        return "No image"
    profile_pic_preview.short_description = 'Profile Picture'
    profile_pic_preview.allow_tags = True

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('course_code', 'title', 'faculty', 'credits', 'total_hours')
    list_filter = ('faculty', 'credits')
    search_fields = ('course_code', 'title')
    ordering = ('course_code',)

@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('subject', 'day', 'start_time', 'end_time', 'room', 'is_active')
    list_filter = ('day', 'is_active', 'subject__faculty')
    search_fields = ('subject__title', 'room')
    ordering = ('day', 'start_time')

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'timestamp', 'rfid_id', 'status')
    list_filter = ('status', 'timestamp', 'subject__faculty')
    search_fields = ('student__name', 'student__student_id', 'rfid_id')
    ordering = ('-timestamp',)
    date_hierarchy = 'timestamp'

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'enrollment_date')
    list_filter = ('subject__faculty', 'enrollment_date')
    search_fields = ('student__first_name', 'student__last_name', 'student__student_id', 'subject__title')
    ordering = ('enrollment_date',)

@admin.register(AttendanceSummary)
class AttendanceSummaryAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'total_classes', 'attended_classes', 'percentage')
    list_filter = ('subject__faculty',)
    search_fields = ('student__name', 'student__student_id', 'subject__title')
    ordering = ('-percentage',)

@admin.register(WeeklyReport)
class WeeklyReportAdmin(admin.ModelAdmin):
    list_display = ('week_start', 'week_end', 'generated_date', 'report_file')
    list_filter = ('generated_date',)
    search_fields = ('week_start', 'week_end')
    ordering = ('-generated_date',)

# Customize User admin
admin.site.unregister(User)
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')

# Customize admin site
admin.site.site_header = "Smart Attendance System Administration"
admin.site.site_title = "Smart Attendance Admin"
admin.site.index_title = "Welcome to Smart Attendance Admin"




