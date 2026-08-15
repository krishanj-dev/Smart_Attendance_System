import os
import django
from django.conf import settings
from django.core.mail import send_mail

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

def test_email():
    try:
        send_mail(
            'Test Email from Smart Attend',
            'This is a test email to verify email configuration.',
            settings.DEFAULT_FROM_EMAIL,
            ['krishsanju534@gmail.com'],  # Send to yourself for testing
            fail_silently=False,
        )
        print("Email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")

if __name__ == '__main__':
    test_email()
