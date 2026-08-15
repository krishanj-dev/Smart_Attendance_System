import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from attendance.models import Faculty

def cleanup():
    allowed_codes = ['TECH', 'SCI', 'BUS']
    to_delete = Faculty.objects.exclude(code__in=allowed_codes)
    
    print(f"Planning to delete {to_delete.count()} faculties...")
    for faculty in to_delete:
        print(f"Deleting: {faculty.name} ({faculty.code})")
        
    to_delete.delete()
    print("Cleanup completed successfully.")

if __name__ == "__main__":
    cleanup()
