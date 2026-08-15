from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from attendance.models import Subject, Faculty

User = get_user_model()

class SubjectAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.client.force_authenticate(user=self.user)
        
        self.faculty = Faculty.objects.create(name='Engineering', code='ENG', color='#FF0000')
        Subject.objects.create(
            title='Test Subject 1', 
            course_code='TS101', 
            faculty=self.faculty,
            total_hours=40,
            credits=3
        )
        Subject.objects.create(
            title='Test Subject 2', 
            course_code='TS102', 
            faculty=self.faculty,
            total_hours=40,
            credits=3
        )

    def test_list_subjects_no_pagination(self):
        url = '/api/subjects/' # Assuming standard router URL
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check that response data is a list, not a dict (paginated)
        self.assertIsInstance(response.data, list)
        self.assertEqual(len(response.data), 2)
