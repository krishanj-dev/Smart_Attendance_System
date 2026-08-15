import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.models import Subject, Faculty

with open('db_check.txt', 'w') as f:
    f.write("--- FACULTIES ---\n")
    for fac in Faculty.objects.all():
        f.write(f"ID: {fac.id}, Name: {fac.name}, Code: '{fac.code}'\n")

    f.write("\n--- SUBJECTS ---\n")
    subjects = Subject.objects.all()
    if not subjects:
        f.write("No subjects found.\n")
    else:
        for s in subjects:
            f.write(f"ID: {s.id}, Code: {s.course_code}, Title: {s.title}, Faculty Code: '{s.faculty.code}'\n")

print("Done")
