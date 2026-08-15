from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'faculties', views.FacultyViewSet)
router.register(r'students', views.StudentViewSet)
router.register(r'subjects', views.SubjectViewSet)
router.register(r'schedules', views.ScheduleViewSet)
router.register(r'enrollments', views.EnrollmentViewSet)
router.register(r'attendances', views.AttendanceViewSet)
router.register(r'attendance-summaries', views.AttendanceSummaryViewSet)
router.register(r'reports', views.GeneratedReportViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    path('dashboard/', views.DashboardStatsView.as_view(), name='dashboard'),
    path('attendance/rfid/', views.RFIDAttendanceView.as_view(), name='rfid-attendance'),
    path('attendance/mark/', views.MarkAttendanceView.as_view(), name='mark-attendance'),
    path('attendance/today/', views.TodayAttendanceView.as_view(), name='today-attendance'),
    path('search/', views.SearchView.as_view(), name='search'),
    path('eligibility/', views.EligibilityView.as_view(), name='eligibility'),
    path('reports/generate/', views.GenerateReportView.as_view(), name='generate-report'),
    path('reports/<int:pk>/download/', views.ReportDownloadView.as_view(), name='download-report'),
]
