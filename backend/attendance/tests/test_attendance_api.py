from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from attendance.models import Student, Subject, Faculty, Attendance
import datetime

User = get_user_model()

class AttendanceAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.force_authenticate(user=self.user)
        
        self.faculty = Faculty.objects.create(name='Engineering', code='ENG', color='#FF0000')
        self.subject = Subject.objects.create(
            title='Test Subject', 
            course_code='TS101', 
            faculty=self.faculty,
            total_hours=40,
            credits=3
        )
        self.student = Student.objects.create(
            student_id='S12345',
            first_name='John',
            last_name='Doe',
            email='john@example.com',
            faculty=self.faculty,
            rfid_id='RFID12345',
            gender='M'
        )

    def test_today_attendance_empty(self):
        url = reverse('today-attendance')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_mark_attendance_manual(self):
        url = reverse('mark-attendance')
        data = {
            'subject_id': self.subject.id,
            'student_id': self.student.student_id,
            'status': 'present'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(Attendance.objects.count(), 1)
        self.assertEqual(Attendance.objects.get().status, 'present')

    def test_mark_attendance_rfid(self):
        url = reverse('mark-attendance')
        data = {
            'subject_id': self.subject.id,
            'rfid_id': self.student.rfid_id,
            'status': 'present'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Attendance.objects.count(), 1)
        self.assertEqual(Attendance.objects.get().status, 'present')

    def test_todays_attendance_list(self):
        # Mark one attendance first
        Attendance.objects.create(
            student=self.student,
            subject=self.subject,
            status='present',
            marked_by=self.user
        )
        
        url = reverse('today-attendance')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['student_name'], 'John Doe')
