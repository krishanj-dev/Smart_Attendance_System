from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.core.validators import MinValueValidator, MaxValueValidator
import os

class Faculty(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#4F46E5')  # Hex color code

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Faculties"

class Student(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    student_id = models.CharField(max_length=20, unique=True)
    rfid_id = models.CharField(max_length=20, unique=True, blank=True, null=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    address = models.TextField(blank=True)
    profile_pic = models.ImageField(upload_to='student_profiles/', blank=True, null=True)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE)
    date_of_birth = models.DateField(blank=True, null=True)
    enrollment_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return f"{self.student_id} - {self.full_name}"

    class Meta:
        ordering = ['student_id']

class Subject(models.Model):
    course_code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    credits = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(6)])
    total_hours = models.IntegerField(validators=[MinValueValidator(1)])
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.course_code} - {self.title}"

    class Meta:
        ordering = ['course_code']

class Schedule(models.Model):
    DAYS_OF_WEEK = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ]

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    day = models.CharField(max_length=10, choices=DAYS_OF_WEEK)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=20, default='TBA')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.subject.course_code} - {self.day} {self.start_time}-{self.end_time}"

    class Meta:
        ordering = ['day', 'start_time']
        unique_together = ['subject', 'day', 'start_time']

class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    enrollment_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.student_id} - {self.subject.course_code}"

    class Meta:
        unique_together = ['student', 'subject']

class Attendance(models.Model):
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
        ('Excused', 'Excused'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    rfid_id = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Present')
    marked_by = models.CharField(max_length=50, default='RFID')  # RFID or Manual
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.student.student_id} - {self.subject.course_code} - {self.timestamp.date()}"

    class Meta:
        ordering = ['-timestamp']
        # Removed invalid unique_together

class AttendanceSummary(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    total_classes = models.IntegerField(default=0)
    attended_classes = models.IntegerField(default=0)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    last_updated = models.DateTimeField(auto_now=True)

    @property
    def is_eligible(self):
        return self.percentage >= 80.00

    def __str__(self):
        return f"{self.student.student_id} - {self.subject.course_code}: {self.percentage}%"

    class Meta:
        unique_together = ['student', 'subject']

class GeneratedReport(models.Model):
    REPORT_TYPES = [
        ('weekly', 'Weekly Report'),
        ('subject', 'Subject Report'),
        ('student', 'Student Report'),
        ('faculty', 'Faculty Report'),
    ]

    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, blank=True, null=True)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, blank=True, null=True)
    student = models.ForeignKey(Student, on_delete=models.SET_NULL, blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    generated_date = models.DateTimeField(auto_now_add=True)
    file = models.FileField(upload_to='generated_reports/', blank=True, null=True)

    @property
    def faculty_name(self):
        return self.faculty.name if self.faculty else None

    def __str__(self):
        return f"{self.report_type} - {self.generated_date}"

    class Meta:
        ordering = ['-generated_date']

class WeeklyReport(models.Model):
    week_start = models.DateField()
    week_end = models.DateField()
    generated_date = models.DateTimeField(auto_now_add=True)
    report_file = models.FileField(upload_to='reports/')
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return f"Report: {self.week_start} to {self.week_end}"

    class Meta:
        ordering = ['-generated_date']

class AdminUser(AbstractUser):
    is_admin = models.BooleanField(default=True)

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='adminuser_set',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='adminuser_set',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions',
    )

    class Meta:
        verbose_name = 'Admin User'
        verbose_name_plural = 'Admin Users'
