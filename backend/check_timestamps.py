import os
import django
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.models import Attendance

print(f"Current server time: {timezone.now()}")
print(f"Current server date: {timezone.now().date()}")

for a in Attendance.objects.all():
    print(f"ID: {a.id}, Status: {a.status}, Timestamp: {a.timestamp}, Date: {a.timestamp.date()}")
