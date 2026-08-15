import os
import django
from django.test import RequestFactory
from django.contrib.auth.models import User

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.views import DashboardStatsView

def test_dashboard_stats():
    # Setup request
    factory = RequestFactory()
    user = User.objects.get(username='admin')
    request = factory.get('/api/dashboard/')
    request.user = user
    
    # Get view response
    view = DashboardStatsView.as_view()
    response = view(request)
    
    print(f"Status Code: {response.status_code}")
    print("Faculty Stats:")
    import json
    print(json.dumps(response.data['faculty_stats'], indent=2))
    print(f"Overall Avg: {response.data['average_attendance_percentage']}%")

if __name__ == "__main__":
    test_dashboard_stats()
