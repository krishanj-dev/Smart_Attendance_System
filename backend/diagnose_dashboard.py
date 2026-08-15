import os
import django
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.models import Attendance, Faculty, Subject, Student
from attendance.views import DashboardStatsView
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory

factory = APIRequestFactory()
request = factory.get('/api/dashboard/')
view = DashboardStatsView()
view.request = request

response = view.get(request)
print(f"API Response Data: {response.data}")

print("\n--- Diagnostic Info ---")
for s_c in Attendance.STATUS_CHOICES:
    db_count = Attendance.objects.filter(status=s_c[0]).count()
    print(f"Status in choices: '{s_c[0]}', Count in DB: {db_count}")

all_statuses = Attendance.objects.values_list('status', flat=True).distinct()
print(f"All distinct statuses in DB: {list(all_statuses)}")
