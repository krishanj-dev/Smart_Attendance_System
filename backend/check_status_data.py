import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.models import Attendance

statuses = Attendance.objects.values_list('status', flat=True).distinct()
print(f"Current statuses in DB: {list(statuses)}")

for s in statuses:
    count = Attendance.objects.filter(status=s).count()
    print(f"Status '{s}': {count} records")
    if s != s.capitalize():
        print(f"Updating '{s}' to '{s.capitalize()}'...")
        Attendance.objects.filter(status=s).update(status=s.capitalize())
