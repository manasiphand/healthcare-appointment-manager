# Quick Start Guide
## Healthcare Appointment Manager

Get the application running locally in under 10 minutes!

---

## Prerequisites

- Python 3.9+ installed
- Node.js 16+ installed
- PostgreSQL 12+ installed
- Git installed

---

## Step 1: Clone Repository

```bash
git clone <your-repository-url>
cd healthcare-appointment-manager
```

---

## Step 2: Backend Setup (5 minutes)

### 2.1 Create Virtual Environment

```bash
cd backend

# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2.2 Install Dependencies

```bash
pip install -r requirements.txt
```

### 2.3 Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your settings
# Minimum required for local testing:
```

**Minimal `.env` configuration:**
```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_DB=healthcare_db

SECRET_KEY=your-secret-key-at-least-32-characters-long

# Optional but recommended
OPENAI_API_KEY=sk-your-key-here
SENDGRID_API_KEY=SG.your-key-here
FROM_EMAIL=test@yourdomain.com
```

### 2.4 Create Database

```bash
# Using psql
psql -U postgres

# In psql terminal
CREATE DATABASE healthcare_db;
\q
```

Or use PostgreSQL GUI like pgAdmin.

### 2.5 Start Backend

```bash
# Development mode with auto-reload
python run.py

# Or using uvicorn directly
uvicorn app.main:app --reload
```

Backend will start at: **http://localhost:8000**

API Docs available at: **http://localhost:8000/docs**

---

## Step 3: Frontend Setup (3 minutes)

Open a **new terminal window**:

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will start at: **http://localhost:3000**

---

## Step 4: Create Admin User (1 minute)

Open a **new terminal window** in the backend directory:

```bash
cd backend
# Activate virtual environment
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# Start Python shell
python
```

In Python shell:

```python
from app.db.session import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()

admin = User(
    email="admin@test.com",
    hashed_password=get_password_hash("admin123"),
    full_name="Admin User",
    role=UserRole.ADMIN,
    is_active=True
)

db.add(admin)
db.commit()
print("✅ Admin user created!")
print("Email: admin@test.com")
print("Password: admin123")

exit()
```

---

## Step 5: Test the Application

### 5.1 Open Frontend

Go to: **http://localhost:3000**

### 5.2 Login as Admin

- Email: `admin@test.com`
- Password: `admin123`

### 5.3 Create a Doctor

1. Click "Create New Doctor"
2. Fill in the form:
   - Full Name: Dr. Jane Smith
   - Email: doctor@test.com
   - Password: doctor123
   - Specialization: Cardiology
   - Slot Duration: 30 minutes
   - Add working hours (e.g., Monday 9:00 AM - 5:00 PM)
3. Click "Create Doctor Profile"

### 5.4 Register as Patient

1. Logout from admin account
2. Click "Register here"
3. Fill in:
   - Full Name: John Doe
   - Email: patient@test.com
   - Password: patient123
4. Click "Register"

### 5.5 Book an Appointment

1. Click "Book New Appointment"
2. Search for "Cardiology"
3. Select Dr. Jane Smith
4. Choose a date and time slot
5. Add symptoms:
   - Symptom: Chest pain
   - Description: Sharp pain in chest
   - Duration: 2 days
   - Severity: Moderate
6. Click "Confirm Appointment"

### 5.6 View AI Summary

After booking, you'll see:
- Urgency Level (Low/Medium/High)
- Chief Complaint
- Suggested Questions

### 5.7 Test Doctor Portal

1. Logout and login as doctor
   - Email: doctor@test.com
   - Password: doctor123
2. View appointments
3. Click on appointment to see pre-visit summary
4. Add post-visit notes and prescriptions
5. View AI-generated patient-friendly summary

---

## Troubleshooting

### Backend Issues

**Database Connection Error:**
```
sqlalchemy.exc.OperationalError: could not connect to server
```
**Solution:** 
- Verify PostgreSQL is running
- Check credentials in `.env`
- Ensure database `healthcare_db` exists

**Import Error:**
```
ModuleNotFoundError: No module named 'fastapi'
```
**Solution:**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

**Port Already in Use:**
```
Error: [Errno 48] Address already in use
```
**Solution:**
- Kill process on port 8000: `lsof -ti:8000 | xargs kill`
- Or use different port: `uvicorn app.main:app --port 8001`

### Frontend Issues

**Module Not Found:**
```
Error: Cannot find module 'react'
```
**Solution:**
- Run `npm install` in frontend directory
- Delete `node_modules` and reinstall if persistent

**API Connection Error:**
```
Network Error
```
**Solution:**
- Verify backend is running on port 8000
- Check browser console for CORS errors
- Verify `VITE_API_URL` in frontend/.env

**Build Error:**
```
TypeError: Cannot read property 'map' of undefined
```
**Solution:**
- Check API is returning data correctly
- Verify authentication token is valid
- Check browser console for detailed error

### LLM Features Not Working

**No AI Summary Generated:**
- This is expected if `OPENAI_API_KEY` is not set
- System will use fallback summaries
- Appointments will still work normally

**To enable AI features:**
1. Get OpenAI API key from https://platform.openai.com
2. Add to `.env`: `OPENAI_API_KEY=sk-your-key`
3. Restart backend server

### Email Notifications Not Sending

**Emails not received:**
- This is expected if `SENDGRID_API_KEY` is not set
- System will log emails to console
- Appointments will still work normally

**To enable emails:**
1. Create SendGrid account at https://sendgrid.com
2. Get API key from dashboard
3. Verify sender email
4. Add to `.env`: `SENDGRID_API_KEY=SG.your-key`
5. Restart backend server

---

## Next Steps

### Learn the System

1. **Read Documentation:**
   - `README.md` - Comprehensive guide
   - `SYSTEM_DESIGN.md` - Architecture details
   - `API_DOCUMENTATION.md` - API reference

2. **Explore Features:**
   - Book multiple appointments
   - Test leave management
   - Try different specializations
   - Add prescriptions

3. **Test Scenarios:**
   - Double-booking prevention (try booking same slot twice)
   - Doctor leave conflicts
   - Appointment cancellation
   - Post-visit summaries

### Customize

1. **Modify UI:**
   - Edit `frontend/src/index.css` for styling
   - Customize components in `frontend/src/pages/`

2. **Add Features:**
   - Payment integration
   - Video consultations
   - Patient medical history
   - Advanced analytics

3. **Configure Services:**
   - Set up Google Calendar OAuth
   - Configure Redis for background jobs
   - Add email templates

### Deploy

When ready to deploy:
1. Read `DEPLOYMENT_GUIDE.md`
2. Set up production services (Railway, Vercel)
3. Configure environment variables
4. Test thoroughly before launch

---

## Development Tips

### Hot Reload

Both backend and frontend support hot reload:
- Backend: Auto-reloads on file changes
- Frontend: Instant updates in browser

### API Testing

Use FastAPI's built-in docs:
- Interactive API: http://localhost:8000/docs
- Alternative UI: http://localhost:8000/redoc

### Database GUI

Use pgAdmin or DBeaver to:
- View tables and data
- Run SQL queries
- Monitor connections

### VS Code Extensions

Recommended:
- Python
- Pylance
- ES7+ React/Redux/React-Native snippets
- Prettier
- GitLens

---

## Common Commands

### Backend

```bash
# Start server
python run.py

# Run with custom port
uvicorn app.main:app --port 8001

# View logs
# Logs appear in terminal

# Install new package
pip install package-name
pip freeze > requirements.txt
```

### Frontend

```bash
# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Install new package
npm install package-name
```

### Database

```bash
# Connect to database
psql -U postgres -d healthcare_db

# Common queries
SELECT * FROM users;
SELECT * FROM appointments WHERE status = 'confirmed';
SELECT * FROM doctors JOIN users ON doctors.user_id = users.id;

# Reset database (WARNING: Deletes all data)
DROP DATABASE healthcare_db;
CREATE DATABASE healthcare_db;
```

---

## Success! 🎉

You now have a fully functional Healthcare Appointment Manager running locally!

### What You Can Do Now:

✅ Admin can create and manage doctors  
✅ Patients can book appointments  
✅ Doctors can view appointments and add notes  
✅ AI summaries for symptoms (if OpenAI configured)  
✅ Email notifications (if SendGrid configured)  
✅ Calendar integration (if Google Calendar configured)  

### Need Help?

- Check `README.md` for detailed documentation
- Review `SYSTEM_DESIGN.md` for architecture
- Open an issue on GitHub
- Check API docs at http://localhost:8000/docs

**Happy coding! 🚀**
