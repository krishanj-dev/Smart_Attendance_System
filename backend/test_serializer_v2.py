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
with open('serializer_output_v2.txt', 'w', encoding='utf-8') as f:
    f.write(json_data.decode('utf-8'))
print("Done")
