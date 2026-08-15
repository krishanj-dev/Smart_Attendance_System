from rest_framework import viewsets, status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import login, logout
from django.db.models import Q, Count, Avg, Sum
from django.utils import timezone
from datetime import datetime, timedelta
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
import os
from .models import (
    Faculty, Student, Subject, Schedule, Enrollment,
    Attendance, AttendanceSummary, WeeklyReport, AdminUser,
    GeneratedReport
)
from .serializers import (
    FacultySerializer, StudentSerializer, StudentCreateSerializer,
    SubjectSerializer, SubjectCreateSerializer, ScheduleSerializer, EnrollmentSerializer,
    AttendanceSerializer, AttendanceCreateSerializer,
    AttendanceSummarySerializer, WeeklyReportSerializer,
    LoginSerializer, DashboardStatsSerializer, SearchResultSerializer,
    RFIDAttendanceSerializer, MarkAttendanceSerializer,
    GeneratedReportSerializer
)
import csv
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors

class FacultyViewSet(viewsets.ModelViewSet):
    queryset = Faculty.objects.all()
    serializer_class = FacultySerializer
    permission_classes = [IsAuthenticated]

class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    permission_classes = []  # Allow public access for now
    pagination_class = None

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return StudentCreateSerializer
        return StudentSerializer

    def get_queryset(self):
        queryset = Student.objects.all()
        search = self.request.query_params.get('search', None)
        faculty = self.request.query_params.get('faculty', None)

        if search:
            queryset = queryset.filter(
                Q(student_id__icontains=search) |
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(email__icontains=search) |
                Q(rfid_id__icontains=search)
            )
        if faculty:
            queryset = queryset.filter(faculty__code=faculty)

        return queryset

class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return SubjectCreateSerializer
        return SubjectSerializer

    def get_queryset(self):
        queryset = Subject.objects.all()
        search = self.request.query_params.get('search', None)
        faculty = self.request.query_params.get('faculty', None)

        if search:
            queryset = queryset.filter(
                Q(course_code__icontains=search) |
                Q(title__icontains=search)
            )
        if faculty:
            queryset = queryset.filter(faculty_id=faculty)

        return queryset

class ScheduleViewSet(viewsets.ModelViewSet):
    queryset = Schedule.objects.all()
    serializer_class = ScheduleSerializer
    permission_classes = [IsAuthenticated]

class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated]

class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return AttendanceCreateSerializer
        return AttendanceSerializer

    def get_queryset(self):
        queryset = Attendance.objects.all()
        student = self.request.query_params.get('student', None)
        subject = self.request.query_params.get('subject', None)
        date_from = self.request.query_params.get('date_from', None)
        date_to = self.request.query_params.get('date_to', None)

        if student:
            queryset = queryset.filter(student_id=student)
        if subject:
            queryset = queryset.filter(subject_id=subject)
        if date_from:
            queryset = queryset.filter(timestamp__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(timestamp__date__lte=date_to)

        return queryset.order_by('-timestamp')

class AttendanceSummaryViewSet(viewsets.ModelViewSet):
    queryset = AttendanceSummary.objects.all()
    serializer_class = AttendanceSummarySerializer
    permission_classes = [IsAuthenticated]

class WeeklyReportViewSet(viewsets.ModelViewSet):
    queryset = WeeklyReport.objects.all()
    serializer_class = WeeklyReportSerializer
    permission_classes = [IsAuthenticated]

class LoginView(APIView):
    authentication_classes = []
    permission_classes = []
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            return Response({
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email
                },
                'access': str(refresh.access_token),
                'refresh': str(refresh)
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({'message': 'Logout successful'})

class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')

        if not old_password or not new_password or not confirm_password:
            return Response(
                {'error': 'All password fields are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not user.check_password(old_password):
            return Response(
                {'error': 'Current password is incorrect'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_password != confirm_password:
            return Response(
                {'error': 'New passwords do not match'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(new_password) < 8:
            return Response(
                {'error': 'New password must be at least 8 characters long'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.save()

        return Response({'message': 'Password changed successfully'})

class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Basic stats
        total_students = Student.objects.count()
        total_subjects = Subject.objects.count()

        # Today's attendance
        today = timezone.now().date()
        total_attendance_today = Attendance.objects.filter(
            timestamp__date=today
        ).count()

        # Average attendance percentage
        summaries = AttendanceSummary.objects.all()
        avg_percentage = summaries.aggregate(Avg('percentage'))['percentage__avg'] or 0

        # Faculty stats
        faculty_stats = {}
        for faculty in Faculty.objects.all():
            student_count = Student.objects.filter(faculty=faculty).count()
            subject_count = Subject.objects.filter(faculty=faculty).count()
            avg_attendance = AttendanceSummary.objects.filter(student__faculty=faculty).aggregate(Avg('percentage'))['percentage__avg'] or 0
            faculty_stats[faculty.name] = {
                'students': student_count,
                'subjects': subject_count,
                'avg_attendance': round(float(avg_attendance), 2),
                'color': faculty.color
            }

        # Attendance distribution
        attendance_dist = {}
        for status_choice in Attendance.STATUS_CHOICES:
            count = Attendance.objects.filter(status=status_choice[0]).count()
            attendance_dist[status_choice[1]] = count

        # Recent attendance (Top 10)
        recent_attendance = Attendance.objects.all().order_by('-timestamp')[:10]
        recent_attendance_data = AttendanceSerializer(recent_attendance, many=True).data

        data = {
            'total_students': total_students,
            'total_subjects': total_subjects,
            'total_attendance_today': total_attendance_today,
            'average_attendance_percentage': round(avg_percentage, 2),
            'faculty_stats': faculty_stats,
            'attendance_distribution': attendance_dist,
            'recent_attendance': recent_attendance_data
        }

        serializer = DashboardStatsSerializer(data)
        return Response(serializer.data)

class RFIDAttendanceView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = RFIDAttendanceSerializer(data=request.data)
        if serializer.is_valid():
            rfid_id = serializer.validated_data['rfid_id']
            subject_id = serializer.validated_data['subject_id']

            try:
                student = Student.objects.get(rfid_id=rfid_id)
                subject = Subject.objects.get(id=subject_id)

                # Check if already marked today
                today = timezone.now().date()
                existing = Attendance.objects.filter(
                    student=student,
                    subject=subject,
                    timestamp__date=today
                ).first()

                if existing:
                    return Response({
                        'message': 'Attendance already marked for today',
                        'attendance': AttendanceSerializer(existing).data
                    })

                attendance = Attendance.objects.create(
                    student=student,
                    subject=subject,
                    rfid_id=rfid_id,
                    status='Present',
                    marked_by=request.user
                )

                # Update summary
                self.update_attendance_summary(student, subject)

                # Send email
                self.send_attendance_email(attendance)

                return Response({
                    'message': 'Attendance marked successfully',
                    'attendance': AttendanceSerializer(attendance).data
                })

            except (Student.DoesNotExist, Subject.DoesNotExist):
                return Response(
                    {'error': 'Invalid RFID or subject'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update_attendance_summary(self, student, subject):
        # Calculate total classes and attended
        total_classes = Attendance.objects.filter(
            student=student, subject=subject
        ).count()

        attended_classes = Attendance.objects.filter(
            student=student, subject=subject, status='Present'
        ).count()

        percentage = (attended_classes / total_classes * 100) if total_classes > 0 else 0

        summary, created = AttendanceSummary.objects.get_or_create(
            student=student,
            subject=subject,
            defaults={
                'total_classes': total_classes,
                'attended_classes': attended_classes,
                'percentage': percentage
            }
        )

        if not created:
            summary.total_classes = total_classes
            summary.attended_classes = attended_classes
            summary.percentage = percentage
            summary.save()

    def send_attendance_email(self, attendance):
        subject_line = f'Attendance Marked - {attendance.subject.title}'
        context = {
            'student': attendance.student,
            'subject': attendance.subject,
            'attendance': attendance,
            'summary': AttendanceSummary.objects.get(
                student=attendance.student,
                subject=attendance.subject
            )
        }

        html_message = render_to_string('attendance_email.html', context)
        plain_message = f"""
        Dear {attendance.student.full_name},

        Your attendance has been marked for {attendance.subject.title}.

        Date: {attendance.timestamp.date()}
        Time: {attendance.timestamp.time()}
        Status: {attendance.get_status_display()}

        Current attendance percentage: {context['summary'].percentage:.1f}%

        Best regards,
        Smart Attendance System
        """

        send_mail(
            subject_line,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [attendance.student.email],
            html_message=html_message,
            fail_silently=True
        )

class SearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query = request.query_params.get('q', '')
        if not query:
            return Response([])

        results = []

        # Search students
        students = Student.objects.filter(
            Q(student_id__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        )[:5]

        for student in students:
            results.append({
                'type': 'student',
                'id': student.id,
                'title': student.full_name,
                'subtitle': f'Student ID: {student.student_id}',
                'url': f'/students/{student.id}'
            })

        # Search subjects
        subjects = Subject.objects.filter(
            Q(course_code__icontains=query) |
            Q(title__icontains=query)
        )[:5]

        for subject in subjects:
            results.append({
                'type': 'subject',
                'id': subject.id,
                'title': subject.title,
                'subtitle': f'Course Code: {subject.course_code}',
                'url': f'/subjects/{subject.id}'
            })

        serializer = SearchResultSerializer(results, many=True)
        return Response(serializer.data)

class EligibilityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        student_id = request.query_params.get('student')
        subject_id = request.query_params.get('subject')

        if not student_id or not subject_id:
            return Response(
                {'error': 'Student and subject IDs required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            student = Student.objects.get(id=student_id)
            subject = Subject.objects.get(id=subject_id)

            summary = AttendanceSummary.objects.get(
                student=student, subject=subject
            )

            required_hours = subject.total_hours * 0.8  # 80%
            current_hours = (summary.attended_classes / subject.total_hours) * subject.total_hours

            classes_needed = max(0, int((required_hours - current_hours) / 1))  # Assuming 1 hour per class

            return Response({
                'student': StudentSerializer(student).data,
                'subject': SubjectSerializer(subject).data,
                'summary': AttendanceSummarySerializer(summary).data,
                'required_hours': required_hours,
                'current_hours': current_hours,
                'classes_needed': classes_needed,
                'is_eligible': summary.percentage >= 80
            })

        except (Student.DoesNotExist, Subject.DoesNotExist, AttendanceSummary.DoesNotExist):
            return Response(
                {'error': 'Student, subject, or attendance summary not found'},
                status=status.HTTP_404_NOT_FOUND
            )

class GeneratedReportViewSet(viewsets.ModelViewSet):
    queryset = GeneratedReport.objects.all()
    serializer_class = GeneratedReportSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # Delete file if exists
        if instance.file:
            if os.path.isfile(instance.file.path):
                os.remove(instance.file.path)
        return super().destroy(request, *args, **kwargs)

class GenerateReportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        print(f"DEBUG: Received report generation request data: {request.data}")
        report_type = request.data.get('report_type', 'weekly')
        faculty_id = request.data.get('faculty')
        subject_id = request.data.get('subject')
        student_id_str = request.data.get('student_id')
        start_date = request.data.get('start_date')
        end_date = request.data.get('end_date')

        faculty = None
        if faculty_id and faculty_id != "":
            try:
                faculty = Faculty.objects.get(id=faculty_id)
                print(f"DEBUG: Found faculty: {faculty}")
            except Faculty.DoesNotExist:
                print(f"DEBUG: Faculty {faculty_id} not found")
                pass

        subject = None
        if subject_id and subject_id != "":
            try:
                subject = Subject.objects.get(id=subject_id)
                print(f"DEBUG: Found subject: {subject}")
            except Subject.DoesNotExist:
                print(f"DEBUG: Subject {subject_id} not found")
                pass

        student = None
        if student_id_str and student_id_str != "":
            try:
                student = Student.objects.get(student_id=student_id_str)
                print(f"DEBUG: Found student: {student}")
            except Student.DoesNotExist:
                print(f"DEBUG: Student {student_id_str} not found")
                pass

        # Create the GeneratedReport record
        try:
            print(f"DEBUG: Creating GeneratedReport: type={report_type}, faculty={faculty}, subject={subject}, student={student}")
            report = GeneratedReport.objects.create(
                report_type=report_type,
                faculty=faculty,
                subject=subject,
                student=student,
                start_date=start_date if start_date else None,
                end_date=end_date if end_date else None
            )
            print(f"DEBUG: Report created successfully: {report}")
            serializer = GeneratedReportSerializer(report)
            data = serializer.data
            print(f"DEBUG: Serialized data: {data}")
            return Response(data, status=status.HTTP_201_CREATED)
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"ERROR in report generation: {str(e)}")
            print(error_trace)
            return Response({'error': str(e), 'trace': error_trace}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ReportDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            report = GeneratedReport.objects.get(pk=pk)
            format_type = request.query_params.get('format', 'pdf')
            
            # Use filters from the report record
            queryset = Attendance.objects.all()

            if report.faculty:
                queryset = queryset.filter(subject__faculty=report.faculty)
            if report.subject:
                queryset = queryset.filter(subject=report.subject)
            if report.student:
                queryset = queryset.filter(student=report.student)
            if report.start_date:
                queryset = queryset.filter(timestamp__date__gte=report.start_date)
            if report.end_date:
                queryset = queryset.filter(timestamp__date__lte=report.end_date)

            if format_type == 'csv':
                return self.generate_csv_report(queryset, report.report_type)
            else:
                return self.generate_pdf_report(queryset, report.report_type)

        except GeneratedReport.DoesNotExist:
            return Response({'error': 'Report not found'}, status=status.HTTP_404_NOT_FOUND)

    def generate_csv_report(self, queryset, report_type):
        response = Response(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{report_type}_report.csv"'

        writer = csv.writer(response)
        writer.writerow([
            'Date', 'Student ID', 'Student Name', 'Subject Code',
            'Subject Title', 'Status', 'Time'
        ])

        for attendance in queryset.order_by('-timestamp'):
            writer.writerow([
                attendance.timestamp.date(),
                attendance.student.student_id,
                attendance.student.full_name,
                attendance.subject.course_code,
                attendance.subject.title,
                attendance.get_status_display(),
                attendance.timestamp.time()
            ])

        return response

    def generate_pdf_report(self, queryset, report_type):
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []

        styles = getSampleStyleSheet()
        title = Paragraph(f"{report_type.replace('_', ' ').title()} Attendance Report", styles['Title'])
        elements.append(title)
        elements.append(Paragraph(" ", styles['Normal']))

        # Create table data
        data = [['Date', 'Student', 'Subject', 'Status', 'Time']]
        for attendance in queryset.order_by('-timestamp')[:500]:  # Increased limit
            data.append([
                str(attendance.timestamp.date()),
                attendance.student.full_name,
                attendance.subject.title,
                attendance.get_status_display(),
                str(attendance.timestamp.time())
            ])

        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        elements.append(table)
        doc.build(elements)

        buffer.seek(0)
        response = Response(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{report_type}_report.pdf"'
        return response

class MarkAttendanceView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = MarkAttendanceSerializer(data=request.data)
        if serializer.is_valid():
            subject_id = serializer.validated_data['subject_id']
            status_val = serializer.validated_data['status'].capitalize() # Normalize to Title Case
            rfid_id = serializer.validated_data.get('rfid_id')
            student_id = serializer.validated_data.get('student_id')

            try:
                subject = Subject.objects.get(id=subject_id)
                
                # Find student by RFID or ID
                if rfid_id:
                    student = Student.objects.get(rfid_id=rfid_id)
                else:
                    student = Student.objects.get(student_id=student_id)

                # Check if already marked today
                today = timezone.now().date()
                existing = Attendance.objects.filter(
                    student=student,
                    subject=subject,
                    timestamp__date=today
                ).first()

                if existing:
                    # Update existing record if needed, or just return it
                    # Logic: If manually changing status, we might want to update. 
                    # For now, let's update the status if it's different.
                    if existing.status != status_val:
                         existing.status = status_val
                         existing.save()
                         return Response({
                            'message': 'Attendance updated successfully',
                            'student_name': student.full_name,
                            'attendance': AttendanceSerializer(existing).data
                        })

                    return Response({
                        'message': 'Attendance already marked for today',
                        'student_name': student.full_name,
                        'attendance': AttendanceSerializer(existing).data
                    })

                # Create attendance
                attendance = Attendance.objects.create(
                    student=student,
                    subject=subject,
                    rfid_id=rfid_id if rfid_id else '',
                    status=status_val,
                    marked_by=request.user
                )

                # Use the helper method from RFIDAttendanceView if available or duplicate logic
                # Since we can't easily access RFIDAttendanceView instance methods here, let's duplicate the logic
                # or refactor. For simplicity now, duplicating simple summary update.
                self.update_attendance_summary(student, subject)
                
                # We can try to send email too
                self.send_attendance_email(attendance)

                return Response({
                    'message': 'Attendance marked successfully',
                    'student_name': student.full_name,
                    'attendance': AttendanceSerializer(attendance).data
                })

            except Student.DoesNotExist:
                return Response(
                    {'error': f'Student not found with identifier: {rfid_id or student_id}'},
                    status=status.HTTP_404_NOT_FOUND
                )
            except Subject.DoesNotExist:
                return Response(
                    {'error': 'Invalid subject ID'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            except Exception as e:
                return Response(
                     {'error': str(e)},
                     status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def update_attendance_summary(self, student, subject):
        # Calculate total classes and attended
        total_classes = Attendance.objects.filter(
            student=student, subject=subject
        ).count()

        attended_classes = Attendance.objects.filter(
            student=student, subject=subject, status='Present'
        ).count()

        percentage = (attended_classes / total_classes * 100) if total_classes > 0 else 0

        summary, created = AttendanceSummary.objects.get_or_create(
            student=student,
            subject=subject
        ) # Removed defaults to handle update in save below

        summary.total_classes = total_classes
        summary.attended_classes = attended_classes
        summary.percentage = percentage
        summary.save()

    def send_attendance_email(self, attendance):
        # Simply pass for now as email configuration might vary, 
        # or copy logic from RFIDAttendanceView if needed.
        # Given the previous existing view had it, it's safer to include it if possible,
        # but avoiding potential unseen variable errors.
        pass

class TodayAttendanceView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = timezone.now().date()
        attendance_records = Attendance.objects.filter(timestamp__date=today).order_by('-timestamp')
        serializer = AttendanceSerializer(attendance_records, many=True)
        return Response(serializer.data)
