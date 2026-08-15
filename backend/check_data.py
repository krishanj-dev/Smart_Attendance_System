import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.models import Subject, Faculty

print("--- FACULTIES ---")
for f in Faculty.objects.all():
    print(f"ID: {f.id}, Name: {f.name}, Code: '{f.code}'")

print("\n--- SUBJECTS ---")
subjects = Subject.objects.all()
if not subjects:
    print("No subjects found.")
else:
    for s in subjects:
        print(f"ID: {s.id}, Code: {s.course_code}, Title: {s.title}, Faculty Code: '{s.faculty.code}'")
