from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from attendance.models import Faculty, Student, Subject, Schedule, Enrollment
from datetime import time

class Command(BaseCommand):
    help = 'Seed the database with initial data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding data...')

        # Create admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@university.edu', 'admin123')
            self.stdout.write('Created admin user')

        # Create faculties
        faculties_data = [
            {'name': 'Faculty of Technology', 'code': 'TECH', 'description': 'Engineering and Technology programs', 'color': '#000000'},
            {'name': 'Faculty of Applied Science', 'code': 'SCI', 'description': 'Science and Applied Science programs', 'color': '#000000'},
            {'name': 'Faculty of Business Studies', 'code': 'BUS', 'description': 'Business and Management programs', 'color': '#000000'},
        ]

        faculties = {}
        for faculty_data in faculties_data:
            faculty, created = Faculty.objects.get_or_create(
                code=faculty_data['code'],
                defaults=faculty_data
            )
            faculties[faculty_data['code']] = faculty
            if created:
                self.stdout.write(f'Created faculty: {faculty.name}')

        # Create subjects
        subjects_data = [
            {'course_code': 'CS101', 'title': 'Introduction to Computer Science', 'credits': 3, 'total_hours': 45, 'faculty': faculties['TECH'], 'description': 'Basic concepts of computer science'},
            {'course_code': 'CS201', 'title': 'Data Structures and Algorithms', 'credits': 4, 'total_hours': 60, 'faculty': faculties['TECH'], 'description': 'Advanced data structures and algorithms'},
            {'course_code': 'MATH101', 'title': 'Calculus I', 'credits': 3, 'total_hours': 45, 'faculty': faculties['SCI'], 'description': 'Fundamental calculus concepts'},
            {'course_code': 'PHYS101', 'title': 'Physics I', 'credits': 3, 'total_hours': 45, 'faculty': faculties['SCI'], 'description': 'Basic physics principles'},
            {'course_code': 'BUS101', 'title': 'Introduction to Business', 'credits': 3, 'total_hours': 45, 'faculty': faculties['BUS'], 'description': 'Business fundamentals'},
            {'course_code': 'ECON101', 'title': 'Microeconomics', 'credits': 3, 'total_hours': 45, 'faculty': faculties['BUS'], 'description': 'Microeconomic theory'},
        ]

        subjects = {}
        for subject_data in subjects_data:
            subject, created = Subject.objects.get_or_create(
                course_code=subject_data['course_code'],
                defaults=subject_data
            )
            subjects[subject_data['course_code']] = subject
            if created:
                self.stdout.write(f'Created subject: {subject.title}')

        # Create students
        students_data = [
            {'student_id': 'STU001', 'rfid_id': '123456789012', 'first_name': 'John', 'last_name': 'Doe', 'email': 'stu001@university.edu', 'phone': '+1234567890', 'gender': 'M', 'address': '123 Main St', 'faculty': faculties['TECH']},
            {'student_id': 'STU002', 'rfid_id': '123456789013', 'first_name': 'Jane', 'last_name': 'Smith', 'email': 'stu002@university.edu', 'phone': '+1234567891', 'gender': 'F', 'address': '456 Oak Ave', 'faculty': faculties['TECH']},
            {'student_id': 'STU003', 'rfid_id': '123456789014', 'first_name': 'Bob', 'last_name': 'Johnson', 'email': 'stu003@university.edu', 'phone': '+1234567892', 'gender': 'M', 'address': '789 Pine Rd', 'faculty': faculties['SCI']},
            {'student_id': 'STU004', 'rfid_id': '123456789015', 'first_name': 'Alice', 'last_name': 'Brown', 'email': 'stu004@university.edu', 'phone': '+1234567893', 'gender': 'F', 'address': '321 Elm St', 'faculty': faculties['SCI']},
            {'student_id': 'STU005', 'rfid_id': '123456789016', 'first_name': 'Charlie', 'last_name': 'Wilson', 'email': 'stu005@university.edu', 'phone': '+1234567894', 'gender': 'M', 'address': '654 Maple Ln', 'faculty': faculties['BUS']},
            {'student_id': 'STU006', 'rfid_id': '123456789017', 'first_name': 'Diana', 'last_name': 'Davis', 'email': 'stu006@university.edu', 'phone': '+1234567895', 'gender': 'F', 'address': '987 Cedar Dr', 'faculty': faculties['BUS']},
            {'student_id': 'STU007', 'rfid_id': '123456789018', 'first_name': 'Eve', 'last_name': 'Miller', 'email': 'stu007@university.edu', 'phone': '+1234567896', 'gender': 'F', 'address': '147 Birch Ave', 'faculty': faculties['TECH']},
            {'student_id': 'STU008', 'rfid_id': '123456789019', 'first_name': 'Frank', 'last_name': 'Garcia', 'email': 'stu008@university.edu', 'phone': '+1234567897', 'gender': 'M', 'address': '258 Spruce St', 'faculty': faculties['SCI']},
            {'student_id': 'STU009', 'rfid_id': '123456789020', 'first_name': 'Grace', 'last_name': 'Lee', 'email': 'stu009@university.edu', 'phone': '+1234567898', 'gender': 'F', 'address': '369 Willow Rd', 'faculty': faculties['BUS']},
            {'student_id': 'STU010', 'rfid_id': '123456789021', 'first_name': 'Henry', 'last_name': 'Taylor', 'email': 'stu010@university.edu', 'phone': '+1234567899', 'gender': 'M', 'address': '741 Poplar Ln', 'faculty': faculties['TECH']},
        ]

        students = {}
        for student_data in students_data:
            student, created = Student.objects.get_or_create(
                student_id=student_data['student_id'],
                defaults=student_data
            )
            students[student_data['student_id']] = student
            if created:
                self.stdout.write(f'Created student: {student.full_name}')

        # Create enrollments
        enrollments_data = [
            ('STU001', 'CS101'), ('STU001', 'CS201'), ('STU001', 'MATH101'),
            ('STU002', 'CS101'), ('STU002', 'CS201'), ('STU002', 'PHYS101'),
            ('STU003', 'MATH101'), ('STU003', 'PHYS101'), ('STU003', 'BUS101'),
            ('STU004', 'MATH101'), ('STU004', 'PHYS101'), ('STU004', 'ECON101'),
            ('STU005', 'BUS101'), ('STU005', 'ECON101'), ('STU005', 'CS101'),
            ('STU006', 'BUS101'), ('STU006', 'ECON101'), ('STU006', 'MATH101'),
            ('STU007', 'CS101'), ('STU007', 'CS201'), ('STU007', 'PHYS101'),
            ('STU008', 'MATH101'), ('STU008', 'PHYS101'), ('STU008', 'ECON101'),
            ('STU009', 'BUS101'), ('STU009', 'ECON101'), ('STU009', 'CS201'),
            ('STU010', 'CS101'), ('STU010', 'CS201'), ('STU010', 'BUS101'),
        ]

        for student_id, subject_code in enrollments_data:
            Enrollment.objects.get_or_create(
                student=students[student_id],
                subject=subjects[subject_code]
            )

        # Create schedules
        schedules_data = [
            {'subject': subjects['CS101'], 'day': 'Monday', 'start_time': time(9, 0), 'end_time': time(10, 30), 'room': 'Room 101'},
            {'subject': subjects['CS101'], 'day': 'Wednesday', 'start_time': time(9, 0), 'end_time': time(10, 30), 'room': 'Room 101'},
            {'subject': subjects['CS201'], 'day': 'Tuesday', 'start_time': time(10, 45), 'end_time': time(12, 15), 'room': 'Room 102'},
            {'subject': subjects['CS201'], 'day': 'Thursday', 'start_time': time(10, 45), 'end_time': time(12, 15), 'room': 'Room 102'},
            {'subject': subjects['MATH101'], 'day': 'Monday', 'start_time': time(13, 0), 'end_time': time(14, 30), 'room': 'Room 201'},
            {'subject': subjects['MATH101'], 'day': 'Friday', 'start_time': time(13, 0), 'end_time': time(14, 30), 'room': 'Room 201'},
            {'subject': subjects['PHYS101'], 'day': 'Tuesday', 'start_time': time(14, 45), 'end_time': time(16, 15), 'room': 'Room 202'},
            {'subject': subjects['PHYS101'], 'day': 'Thursday', 'start_time': time(14, 45), 'end_time': time(16, 15), 'room': 'Room 202'},
            {'subject': subjects['BUS101'], 'day': 'Wednesday', 'start_time': time(9, 0), 'end_time': time(10, 30), 'room': 'Room 301'},
            {'subject': subjects['BUS101'], 'day': 'Friday', 'start_time': time(9, 0), 'end_time': time(10, 30), 'room': 'Room 301'},
            {'subject': subjects['ECON101'], 'day': 'Monday', 'start_time': time(10, 45), 'end_time': time(12, 15), 'room': 'Room 302'},
            {'subject': subjects['ECON101'], 'day': 'Wednesday', 'start_time': time(10, 45), 'end_time': time(12, 15), 'room': 'Room 302'},
        ]

        for schedule_data in schedules_data:
            Schedule.objects.get_or_create(**schedule_data)

        self.stdout.write(self.style.SUCCESS('Data seeding completed successfully!'))