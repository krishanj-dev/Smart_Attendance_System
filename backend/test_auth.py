import os
import django
from django.contrib.auth import authenticate

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

def test_auth(username, password):
    print(f"Testing auth for {username}...")
    user = authenticate(username=username, password=password)
    if user:
        print(f"Success! User: {user}")
    else:
        print("Failed to authenticate.")
        from django.contrib.auth.models import User
        try:
            u = User.objects.get(username=username)
            print(f"User {username} exists.")
            print(f"User is_active: {u.is_active}")
        except User.DoesNotExist:
            print(f"User {username} does not exist.")

if __name__ == "__main__":
    test_auth('admin', 'admin123')
