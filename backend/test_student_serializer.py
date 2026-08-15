import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.models import Student
from attendance.serializers import StudentSerializer

student = Student.objects.first()
if student:
    serializer = StudentSerializer(student)
    try:
        print(f"Serialized student: {serializer.data.keys()}")
        print("Success!")
    except Exception as e:
        print(f"Serialization failed: {e}")
else:
    print("No students found in DB to test.")
