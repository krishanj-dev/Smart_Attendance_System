# 🎓 UOV Student Attendance Management

A comprehensive RFID-based attendance management system for universities, designed to eliminate fake signatures and provide real-time attendance tracking with modern web technologies.

## 📋 Features

### ✅ Core Features
- **RFID Attendance**: Automated attendance marking using RFID cards
- **Multi-Faculty Support**: Technology, Applied Science, Business Studies
- **80% Eligibility System**: Automatic calculation of exam eligibility
- **Real-time Dashboard**: Live statistics and analytics
- **Email Notifications**: Automatic attendance confirmations
- **Report Generation**: PDF/CSV reports with filtering
- **Search Functionality**: Global search across students and subjects
- **Responsive Design**: Works on all devices

### 🎨 UI Features
- Modern, colorful interface
- Faculty-specific color coding
- Interactive charts and graphs
- Loading states and animations
- Toast notifications
- Form validation

## 🛠️ Tech Stack

### Backend
- **Django 4.2** - Web framework
- **Django REST Framework** - API development
- **SQLite** - Database (development)
- **JWT Authentication** - Secure authentication
- **ReportLab** - PDF generation

### Frontend
- **React 18** - UI framework
- **Bootstrap 5** - CSS framework
- **Axios** - HTTP client
- **Chart.js** - Data visualization
- **React Router** - Navigation
- **Formik + Yup** - Form handling

### RFID Integration
- Serial communication support
- Simulation mode for testing
- Real-time attendance marking

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-repo/smart-attendance-system.git
   cd smart-attendance-system
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_data
   python manage.py runserver
   ```

3. **Frontend Setup** (New Terminal)
   ```bash
   cd frontend
   npm install
   npm start
   ```

4. **RFID Simulation** (Optional - New Terminal)
   ```bash
   python rfid_integration/rfid_simulator.py
   ```

### Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Admin Panel**: http://localhost:8000/admin

### Default Login
- **Username**: admin
- **Password**: admin123

## 📁 Project Structure

```
smart-attendance-system/
├── backend/                    # Django backend
│   ├── attendance/            # Main app
│   │   ├── models.py         # Database models
│   │   ├── serializers.py    # DRF serializers
│   │   ├── views.py          # API views
│   │   ├── urls.py           # URL routing
│   │   ├── admin.py          # Admin customization
│   │   └── management/commands/seed_data.py
│   ├── backend/              # Project settings
│   ├── media/                # Uploaded files
│   └── requirements.txt      # Python dependencies
├── frontend/                  # React frontend
│   ├── src/
│   │   ├── components/       # Reusable components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API services
│   │   ├── utils/           # Utilities
│   │   └── contexts/        # React contexts
│   ├── package.json         # NPM dependencies
│   └── public/              # Static files
├── rfid_integration/         # RFID scripts
├── deployment/               # Deployment configs
└── README.md                # Documentation
```

## 🎨 Color Scheme

| Faculty | Color | Hex Code |
|---------|-------|----------|
| Technology | Purple | #8B5CF6 |
| Applied Science | Blue | #0EA5E9 |
| Business Studies | Orange | #F97316 |

| Status | Color | Hex Code |
|--------|-------|----------|
| Present | Green | #10B981 |
| Absent | Red | #EF4444 |
| Late | Yellow | #F59E0B |
| Excused | Gray | #6B7280 |

## 📊 API Endpoints

### Authentication
- `POST /api/login/` - User login
- `POST /api/logout/` - User logout

### Dashboard
- `GET /api/dashboard/stats/` - Dashboard statistics
- `GET /api/dashboard/faculty-stats/` - Faculty-wise stats
- `GET /api/dashboard/recent-attendance/` - Recent attendance

### CRUD Operations
- `GET/POST /api/students/` - Student management
- `GET/POST /api/subjects/` - Subject management
- `GET/POST /api/attendances/` - Attendance records

### RFID Attendance
- `POST /api/attendance/mark-rfid/` - Mark RFID attendance
- `POST /api/attendance/mark-manual/` - Manual attendance entry

### Reports
- `POST /api/reports/generate/` - Generate reports
- `GET /api/reports/download/<id>/` - Download reports

### Search & Eligibility
- `GET /api/search/` - Global search
- `POST /api/eligibility/check/` - Check 80% eligibility

## 🧪 Testing

### Sample Data
The system comes pre-loaded with:
- 3 faculties
- 10 sample students with RFID IDs
- 6 subjects (2 per faculty)
- Sample schedules and enrollments

### Test RFID IDs
```
123456789012 - John Doe
123456789013 - Jane Smith
123456789014 - Bob Johnson
123456789015 - Alice Brown
123456789016 - Charlie Wilson
123456789017 - Diana Davis
123456789018 - Eve Miller
123456789019 - Frank Garcia
123456789020 - Grace Martinez
123456789021 - Henry Anderson
```

### Testing Steps
1. Login with admin/admin123
2. Check dashboard shows statistics
3. Add a new student with RFID
4. Add a new subject
5. Mark attendance via RFID simulation
6. Check email notification received
7. Generate a weekly report
8. Test 80% eligibility calculation
9. Test search functionality
10. Test faculty filtering

## 🔧 Configuration

### Environment Variables
Create `.env` file in backend directory:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Database Migration
For production, migrate to PostgreSQL:

```bash
# Install PostgreSQL adapter
pip install psycopg2-binary

# Update settings.py DATABASES configuration
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'attendance_db',
        'USER': 'db_user',
        'PASSWORD': 'db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 🚀 Deployment

### Backend Deployment
```bash
# Install production dependencies
pip install gunicorn psycopg2-binary

# Collect static files
python manage.py collectstatic

# Run with Gunicorn
gunicorn backend.wsgi:application --bind 0.0.0.0:8000
```

### Frontend Deployment
```bash
# Build for production
npm run build

# Serve static files (nginx/apache)
```

### Docker Deployment
```bash
# Build images
docker-compose build

# Run services
docker-compose up -d
```

## 📧 Email Configuration

The system sends automatic emails for:
- Attendance confirmations
- Low attendance warnings
- Report notifications

Configure SMTP settings in Django settings for email functionality.

## 🔒 Security Features

- JWT token authentication
- CSRF protection
- Input validation
- SQL injection prevention
- XSS protection
- Secure file uploads

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request





## 🎯 Future Enhancements

-  Mobile app development
-  Advanced analytics with ML
-  Integration with learning management systems
-  Biometric authentication
-  Real-time notifications via WebSocket
-  Multi-language support
-  Advanced reporting with charts
- API rate limiting
-  Backup and recovery system

---

