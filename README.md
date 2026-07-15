# Healthcare Appointment & Follow-up Manager

A comprehensive healthcare appointment platform with separate portals for patients, doctors, and admins. Features AI-powered symptom analysis, automated email notifications, and Google Calendar integration.

## 🚀 Features

### Patient Portal
- Register and login
- Search doctors by specialization
- Book appointments with real-time slot availability
- Submit symptoms before appointments
- View AI-generated pre-visit summaries
- Receive appointment confirmations and reminders via email
- View post-visit summaries and prescriptions
- Cancel appointments
- Google Calendar integration

### Doctor Portal
- View all appointments (upcoming, completed)
- Review patient symptoms and AI-generated pre-visit summaries
- Add post-visit notes, diagnosis, and prescriptions
- AI-generated patient-friendly summaries
- Email notifications for new appointments
- Appointment urgency indicators

### Admin Portal
- Create and manage doctor profiles
- Set doctor working hours and slot durations
- Manage doctor leave days
- Automatic patient notification when doctor is on leave
- View all registered doctors

### Technical Features
- **Double-booking Prevention**: Pessimistic locking with slot hold mechanism
- **LLM Integration**: OpenAI GPT for symptom analysis and post-visit summaries
- **Email Notifications**: SendGrid integration with retry mechanism
- **Google Calendar**: OAuth 2.0 integration for automatic calendar events
- **Background Jobs**: Medication reminders and appointment reminders
- **Role-based Access Control**: Admin, Doctor, Patient roles
- **Graceful LLM Failure Handling**: System continues working if AI services fail

## 📋 Prerequisites

- Python 3.9+
- Node.js 16+
- PostgreSQL 12+
- Redis (for background jobs)
- OpenAI API key (optional, graceful fallback)
- SendGrid API key (optional, will log emails if not configured)
- Google Cloud Project with Calendar API enabled (optional)

## 🛠️ Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd healthcare-appointment-manager
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
```

Edit `.env` file with your configuration:

```env
# Database
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_DB=healthcare_db

# Security
SECRET_KEY=generate-with-openssl-rand-hex-32

# OpenAI (optional)
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-3.5-turbo

# SendGrid (optional)
SENDGRID_API_KEY=your_sendgrid_key
FROM_EMAIL=noreply@yourdomain.com

# Google Calendar (optional)
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
```

### 3. Database Setup

```bash
# Create PostgreSQL database
psql -U postgres
CREATE DATABASE healthcare_db;
\q

# Database tables will be created automatically on first run
```

### 4. Start Redis (for background jobs)

```bash
# On Windows with Docker:
docker run -d -p 6379:6379 redis

# On Linux:
sudo service redis-server start

# On Mac:
brew services start redis
```

### 5. Start Backend Server

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Backend will be available at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

### 6. Frontend Setup

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: `http://localhost:3000`

## 📚 API Documentation

### Authentication Endpoints

#### Register User
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "patient@example.com",
  "password": "password123",
  "full_name": "John Doe",
  "phone": "+1234567890",
  "role": "patient"
}
```

#### Login
```http
POST /api/v1/auth/login-json
Content-Type: application/json

{
  "email": "patient@example.com",
  "password": "password123"
}
```

### Doctor Endpoints

#### Search Doctors
```http
GET /api/v1/doctors/search?specialization=cardiology
Authorization: Bearer <token>
```

#### Create Doctor (Admin only)
```http
POST /api/v1/doctors/
Authorization: Bearer <admin-token>
Content-Type: application/json

{
  "email": "doctor@example.com",
  "password": "password123",
  "full_name": "Dr. Jane Smith",
  "specialization": "Cardiology",
  "qualification": "MBBS, MD",
  "experience_years": 10,
  "consultation_fee": 500,
  "slot_duration_minutes": 30,
  "schedules": [
    {
      "day_of_week": "monday",
      "start_time": "09:00:00",
      "end_time": "17:00:00"
    }
  ]
}
```

#### Add Doctor Leave (Admin only)
```http
POST /api/v1/doctors/{doctor_id}/leaves
Authorization: Bearer <admin-token>
Content-Type: application/json

{
  "doctor_id": 1,
  "leave_date": "2024-12-25",
  "reason": "Holiday"
}
```

### Appointment Endpoints

#### Get Available Slots
```http
GET /api/v1/appointments/doctors/{doctor_id}/available-slots?date=2024-12-20
Authorization: Bearer <token>
```

#### Book Appointment
```http
POST /api/v1/appointments/
Authorization: Bearer <patient-token>
Content-Type: application/json

{
  "doctor_id": 1,
  "appointment_datetime": "2024-12-20T10:00:00",
  "symptoms": [
    {
      "symptom_name": "Headache",
      "description": "Severe headache for 3 days",
      "duration": "3 days",
      "severity": "severe"
    }
  ]
}
```

#### Add Post-Visit Notes (Doctor only)
```http
POST /api/v1/appointments/{appointment_id}/post-visit-notes
Authorization: Bearer <doctor-token>
Content-Type: application/json

{
  "diagnosis": "Migraine",
  "clinical_notes": "Patient experiencing typical migraine symptoms...",
  "prescriptions": [
    {
      "medication_name": "Ibuprofen",
      "dosage": "400mg",
      "frequency": "Twice daily",
      "duration": "7 days",
      "instructions": "Take after meals"
    }
  ]
}
```

#### Cancel Appointment
```http
PUT /api/v1/appointments/{appointment_id}/cancel
Authorization: Bearer <token>
```

## 🗄️ Database Schema

### Users Table
- `id`: Primary key
- `email`: Unique email address
- `hashed_password`: Bcrypt hashed password
- `full_name`: User's full name
- `phone`: Contact number (optional)
- `role`: Enum (admin, doctor, patient)
- `is_active`: Boolean
- `google_calendar_token`: OAuth token (encrypted)
- `google_calendar_refresh_token`: OAuth refresh token

### Doctors Table
- `id`: Primary key
- `user_id`: Foreign key to users
- `specialization`: Medical specialization
- `qualification`: Educational qualifications
- `experience_years`: Years of experience
- `consultation_fee`: Consultation charge
- `bio`: Brief description
- `slot_duration_minutes`: Appointment slot duration

### Doctor Schedules Table
- `id`: Primary key
- `doctor_id`: Foreign key to doctors
- `day_of_week`: Enum (monday-sunday)
- `start_time`: Working hours start
- `end_time`: Working hours end

### Doctor Leaves Table
- `id`: Primary key
- `doctor_id`: Foreign key to doctors
- `leave_date`: Date of leave
- `reason`: Leave reason (optional)

### Appointments Table
- `id`: Primary key
- `patient_id`: Foreign key to users
- `doctor_id`: Foreign key to doctors
- `appointment_datetime`: Scheduled date & time
- `status`: Enum (pending, confirmed, completed, cancelled, no_show)
- `chief_complaint`: AI-generated summary
- `urgency_level`: Enum (Low, Medium, High)
- `pre_visit_summary`: AI-generated text
- `suggested_questions`: JSON array
- `diagnosis`: Doctor's diagnosis
- `clinical_notes`: Doctor's notes
- `post_visit_summary`: AI-generated patient-friendly text
- `patient_calendar_event_id`: Google Calendar event ID
- `doctor_calendar_event_id`: Google Calendar event ID
- `held_until`: Timestamp for slot hold mechanism

### Symptoms Table
- `id`: Primary key
- `appointment_id`: Foreign key to appointments
- `symptom_name`: Name of symptom
- `description`: Detailed description
- `duration`: How long experienced
- `severity`: mild/moderate/severe

### Prescriptions Table
- `id`: Primary key
- `appointment_id`: Foreign key to appointments
- `medication_name`: Medicine name
- `dosage`: Dosage amount
- `frequency`: How often to take
- `duration`: Treatment duration
- `instructions`: Additional instructions

### Notifications Table
- `id`: Primary key
- `user_id`: Foreign key to users
- `notification_type`: Enum
- `status`: Enum (pending, sent, failed)
- `subject`: Email subject
- `message`: Email body
- `email_sent`: Boolean
- `retry_count`: Number of retry attempts
- `sent_at`: Timestamp

## 🤖 LLM Integration

### Pre-Visit Summary Prompt
```
Analyse these symptoms and return: urgency level (Low / Medium / High), 
chief complaint, and three suggested questions for the doctor. 
Symptoms: [symptom details]

Return JSON: {
  "urgency_level": "Low|Medium|High",
  "chief_complaint": "Brief summary",
  "suggested_questions": ["Q1", "Q2", "Q3"]
}
```

### Post-Visit Summary Prompt
```
Convert these clinical notes into a patient-friendly summary with 
medication schedule and follow-up steps:

Diagnosis: [diagnosis]
Clinical Notes: [notes]
Prescriptions: [prescription list]

Create clear, easy-to-understand summary including:
1. What the diagnosis means
2. Medication schedule
3. Follow-up steps
4. When to seek immediate attention
```

### Graceful Failure Handling
- System provides fallback responses if LLM fails
- Appointments continue without AI summaries
- Manual review indicators shown to doctors

## 📧 Email Notifications

### Automated Emails
1. **Booking Confirmation**: Sent to patient and doctor
2. **Appointment Reminder**: 24 hours before appointment
3. **Cancellation Notice**: When appointment is cancelled
4. **Doctor Leave Notification**: When doctor leave affects appointments
5. **Medication Reminders**: Daily reminders for prescriptions

### Email Retry Mechanism
- Failed emails stored in notifications table
- Background job retries every 30 minutes
- Maximum 3 retry attempts
- Tracks retry count and timestamps

## 📅 Google Calendar Integration

### Setup Steps

1. **Create Google Cloud Project**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create new project
   - Enable Google Calendar API

2. **Create OAuth 2.0 Credentials**
   - Navigate to APIs & Services → Credentials
   - Create OAuth 2.0 Client ID
   - Application type: Web application
   - Authorized redirect URIs: `http://localhost:8000/api/v1/auth/google/callback`
   - Download credentials JSON

3. **Configure Environment Variables**
   ```env
   GOOGLE_CLIENT_ID=your_client_id
   GOOGLE_CLIENT_SECRET=your_client_secret
   GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/auth/google/callback
   ```

### Calendar Events
- Created automatically on appointment booking
- Updated on rescheduling
- Deleted on cancellation
- Separate events for patient and doctor
- Reminders: 24 hours and 1 hour before

## 🔒 Security Features

### Authentication
- JWT-based authentication
- Bcrypt password hashing
- Token expiration (24 hours)
- Secure password requirements (min 8 characters)

### Role-Based Access Control
- **Admin**: Manage doctors, schedules, leaves
- **Doctor**: View appointments, add notes
- **Patient**: Book appointments, view records

### Double-Booking Prevention
1. **Pessimistic Locking**: `SELECT FOR UPDATE` on appointment creation
2. **Slot Hold Mechanism**: 5-minute temporary hold during booking
3. **Transaction Isolation**: Prevents race conditions
4. **Conflict Detection**: Checks for existing bookings and held slots

## 🔄 Background Jobs

### Scheduler Configuration
- Uses APScheduler for background tasks
- Runs alongside FastAPI application

### Jobs

1. **Appointment Reminders**
   - Frequency: Every hour
   - Sends reminders 24 hours before appointments

2. **Medication Reminders**
   - Frequency: Daily at 9 AM
   - Reminds patients about prescribed medications

3. **Notification Retry**
   - Frequency: Every 30 minutes
   - Retries failed email notifications
   - Max 3 attempts

## 🚀 Deployment

### Backend Deployment (Railway/Render)

1. **Prepare for deployment**
   ```bash
   # Create Procfile (if needed)
   echo "web: uvicorn app.main:app --host 0.0.0.0 --port \$PORT" > Procfile
   ```

2. **Environment Variables**
   - Set all variables from `.env.example`
   - Use production database URL
   - Use production secret key

3. **Deploy to Railway**
   ```bash
   railway login
   railway init
   railway up
   ```

### Frontend Deployment (Vercel)

1. **Build configuration**
   ```json
   {
     "buildCommand": "npm run build",
     "outputDirectory": "dist",
     "framework": "vite"
   }
   ```

2. **Environment Variables**
   ```
   VITE_API_URL=https://your-backend-url.railway.app
   ```

3. **Deploy**
   ```bash
   vercel --prod
   ```

### Database Deployment
- Use managed PostgreSQL (Railway, Render, ElephantSQL)
- Run migrations if using Alembic
- Ensure connection pooling is configured

### Redis Deployment
- Use managed Redis (Redis Labs, Upstash)
- Update `REDIS_URL` environment variable

## 🧪 Testing

### Manual Testing Workflow

1. **Admin Flow**
   - Register with role "admin"
   - Create doctor profiles
   - Set working hours
   - Add leave days

2. **Patient Flow**
   - Register as patient
   - Search for doctors
   - Book appointment with symptoms
   - View AI summary
   - Receive email confirmation

3. **Doctor Flow**
   - Login as doctor
   - View appointments
   - Review pre-visit summaries
   - Add post-visit notes
   - View AI-generated patient summary

## 📝 Project Structure

```
healthcare-appointment-manager/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       │   ├── auth.py
│   │   │       │   ├── doctors.py
│   │   │       │   └── appointments.py
│   │   │       └── router.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── security.py
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── doctor.py
│   │   │   ├── appointment.py
│   │   │   ├── symptom.py
│   │   │   ├── prescription.py
│   │   │   └── notification.py
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   ├── doctor.py
│   │   │   └── appointment.py
│   │   ├── services/
│   │   │   ├── llm_service.py
│   │   │   ├── email_service.py
│   │   │   ├── calendar_service.py
│   │   │   └── background_jobs.py
│   │   └── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   ├── PatientDashboard.jsx
│   │   │   ├── DoctorDashboard.jsx
│   │   │   ├── AdminDashboard.jsx
│   │   │   ├── BookAppointment.jsx
│   │   │   └── AppointmentDetail.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
├── README.md
└── SYSTEM_DESIGN.md
```

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check PostgreSQL is running
   - Verify credentials in `.env`
   - Ensure database exists

2. **Redis Connection Failed**
   - Check Redis is running
   - Verify `REDIS_URL` in `.env`

3. **LLM API Errors**
   - System will gracefully fallback
   - Check OpenAI API key and quota
   - Appointments will still work

4. **Email Not Sending**
   - Check SendGrid API key
   - Verify sender email is verified
   - System logs emails if not configured

5. **Calendar Integration Not Working**
   - Verify Google OAuth credentials
   - Check redirect URI matches
   - System continues without calendar if fails

## 📄 License

This project is created for educational purposes.

## 👥 Support

For issues and questions, please check the documentation or create an issue in the repository.

## 🎯 Key Highlights

- ✅ Complete CRUD operations for all entities
- ✅ Role-based authentication and authorization
- ✅ Double-booking prevention with pessimistic locking
- ✅ AI-powered symptom analysis
- ✅ Automated email notifications with retry mechanism
- ✅ Google Calendar integration
- ✅ Background jobs for reminders
- ✅ Graceful error handling
- ✅ Doctor leave management with patient notification
- ✅ Responsive React frontend
- ✅ Comprehensive API documentation
- ✅ Production-ready deployment guide
