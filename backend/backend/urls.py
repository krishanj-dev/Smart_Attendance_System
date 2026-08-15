# backend/backend/urls.py
from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse
from django.conf import settings
from django.conf.urls.static import static

def home(request):
    return HttpResponse("""
    <h1>🎓 Smart Attendance System</h1>
    <p>API is running at <a href="/api/">/api/</a></p>
    <p>Admin: <a href="/admin/">/admin/</a></p>
    """)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('attendance.urls')),  # Include your app URLs
    path('', home, name='home'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)