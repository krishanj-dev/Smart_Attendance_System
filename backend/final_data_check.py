import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.models import Attendance

print("Checking counts in DB:")
print(f"Total Attendance count: {Attendance.objects.count()}")

for status_val in ['Present', 'present', 'P', 'absent', 'Absent']:
    count = Attendance.objects.filter(status=status_val).count()
    print(f"Status '{status_val}': {count} records")
