import os
import django
import json
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.models import Subject
from attendance.serializers import SubjectSerializer
from rest_framework.renderers import JSONRenderer

subjects = Subject.objects.all()[:5]
serializer = SubjectSerializer(subjects, many=True)
json_data = JSONRenderer().render(serializer.data)
print(json_data.decode('utf-8'))
