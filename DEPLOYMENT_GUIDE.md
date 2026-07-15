# Deployment Guide
## Healthcare Appointment & Follow-up Manager

This guide provides step-by-step instructions for deploying the healthcare appointment management system to production.

---

## Table of Contents
1. [Pre-Deployment Checklist](#pre-deployment-checklist)
2. [Backend Deployment (Railway)](#backend-deployment-railway)
3. [Frontend Deployment (Vercel)](#frontend-deployment-vercel)
4. [Database Setup](#database-setup)
5. [Environment Configuration](#environment-configuration)
6. [Post-Deployment Testing](#post-deployment-testing)
7. [Monitoring & Maintenance](#monitoring--maintenance)

---

## Pre-Deployment Checklist

Before deploying, ensure you have:

- [ ] GitHub account and repository created
- [ ] Railway account (for backend + database)
- [ ] Vercel account (for frontend)
- [ ] OpenAI API key (optional but recommended)
- [ ] SendGrid API key (optional but recommended)
- [ ] Google Cloud Project with Calendar API enabled (optional)
- [ ] All code committed to `main` branch
- [ ] Environment variables documented

---

## Backend Deployment (Railway)

### Step 1: Prepare Repository

```bash
# Ensure you're in the project root
cd healthcare-appointment-manager

# Create .gitignore (already created)
# Ensure sensitive files are not committed
git status

# Commit all changes
git add .
git commit -m "Prepare for deployment"
git push origin main
```

### Step 2: Sign Up for Railway

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Grant Railway access to your repository

### Step 3: Create New Project

1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Choose your repository
4. Railway will detect Python and start building

### Step 4: Configure Backend Service

1. Click on your service
2. Go to "Settings" tab
3. Set **Root Directory**: `backend`
4. Set **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Or use the existing Procfile

### Step 5: Add PostgreSQL Database

1. In your project, click "New"
2. Select "Database" → "PostgreSQL"
3. Railway will provision a database
4. Note the connection URL from "Connect" tab

### Step 6: Add Redis (Optional but Recommended)

1. Click "New" → "Database" → "Redis"
2. Note the connection URL

### Step 7: Configure Environment Variables

In the backend service, go to "Variables" tab and add:

```bash
# Database (automatically provided by Railway if linked)
DATABASE_URL=postgresql://user:pass@host:port/db

# Or individual variables
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_railway_db_password
POSTGRES_SERVER=your_railway_db_host
POSTGRES_PORT=5432
POSTGRES_DB=railway

# Security - CRITICAL: Generate new secret key
SECRET_KEY=<run: openssl rand -hex 32>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# OpenAI (optional)
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-3.5-turbo

# SendGrid (optional)
SENDGRID_API_KEY=SG.your-key-here
FROM_EMAIL=noreply@yourdomain.com

# Google Calendar (optional)
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=https://your-backend-url.railway.app/api/v1/auth/google/callback

# Redis (if added)
REDIS_URL=redis://default:password@host:port

# Application Settings
SLOT_HOLD_DURATION_MINUTES=5
REMINDER_HOURS_BEFORE=24
```

### Step 8: Link Database to Backend

1. In backend service settings
2. Go to "Service Variables"
3. Click "New Variable" → "Add Reference"
4. Select your PostgreSQL database
5. This automatically adds `DATABASE_URL`

### Step 9: Deploy

1. Railway automatically deploys on git push
2. Check "Deployments" tab for status
3. View logs for any errors
4. Note your public URL (e.g., `https://your-app.railway.app`)

### Step 10: Verify Backend

```bash
# Test health endpoint
curl https://your-backend-url.railway.app/health

# Expected response
{"status":"healthy"}

# Test API docs
# Visit: https://your-backend-url.railway.app/docs
```

---

## Frontend Deployment (Vercel)

### Step 1: Prepare Frontend

```bash
cd frontend

# Create production build locally to test
npm install
npm run build

# Test the build
npm run preview
```

### Step 2: Sign Up for Vercel

1. Go to [vercel.com](https://vercel.com)
2. Sign up with GitHub
3. Import your repository

### Step 3: Configure Project

1. Click "New Project"
2. Import your GitHub repository
3. Configure build settings:
   - **Framework Preset**: Vite
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`

### Step 4: Add Environment Variables

In Vercel project settings, add:

```bash
VITE_API_URL=https://your-backend-url.railway.app
```

### Step 5: Deploy

1. Click "Deploy"
2. Vercel will build and deploy
3. Note your production URL (e.g., `https://your-app.vercel.app`)

### Step 6: Configure Custom Domain (Optional)

1. Go to "Settings" → "Domains"
2. Add your custom domain
3. Update DNS records as instructed
4. Update `ALLOWED_ORIGINS` in backend environment variables

---

## Database Setup

### Option 1: Railway PostgreSQL (Recommended)

- Automatically configured when added to project
- Managed backups and scaling
- Connection URL provided automatically

### Option 2: External Database

Services like ElephantSQL, Supabase, or AWS RDS:

1. Create database instance
2. Note connection details
3. Update backend environment variables
4. Ensure IP whitelist includes Railway IPs

### Database Initialization

The application automatically creates tables on first run using SQLAlchemy:

```python
# In app/main.py
Base.metadata.create_all(bind=engine)
```

### Create Initial Admin User

Use Railway CLI or database GUI:

```sql
-- Connect to your database
-- Insert admin user (password: changeme123)
INSERT INTO users (email, hashed_password, full_name, role, is_active, created_at)
VALUES (
  'admin@healthcare.com',
  '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5NU7qQPLcQ5pO',
  'System Admin',
  'admin',
  true,
  NOW()
);
```

Or use Python script:

```python
# create_admin.py
from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.user import User, UserRole

db = SessionLocal()

admin = User(
    email="admin@healthcare.com",
    hashed_password=get_password_hash("your_secure_password"),
    full_name="System Admin",
    role=UserRole.ADMIN,
    is_active=True
)

db.add(admin)
db.commit()
print("Admin user created successfully!")
```

---

## Environment Configuration

### Production Security Checklist

- [ ] Generate strong `SECRET_KEY` (32+ characters)
- [ ] Use environment-specific API keys
- [ ] Enable HTTPS (automatic on Railway/Vercel)
- [ ] Configure CORS for production domain only
- [ ] Set secure password policies
- [ ] Enable database SSL connection
- [ ] Rotate API keys regularly

### Backend Environment Variables

Create a secure configuration:

```bash
# Generate secret key
openssl rand -hex 32

# Set in Railway dashboard under Variables
```

### Frontend Environment Variables

Update in Vercel:

```bash
# Production API URL
VITE_API_URL=https://healthcare-api-production.railway.app
```

### Update CORS Settings

In `backend/app/core/config.py`:

```python
ALLOWED_ORIGINS: List[str] = [
    "https://your-frontend.vercel.app",
    "https://your-custom-domain.com"
]
```

---

## Post-Deployment Testing

### 1. Backend Health Check

```bash
# Health endpoint
curl https://your-backend.railway.app/health

# API documentation
open https://your-backend.railway.app/docs
```

### 2. Test User Registration

```bash
curl -X POST https://your-backend.railway.app/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass123",
    "full_name": "Test User",
    "role": "patient"
  }'
```

### 3. Frontend Access

1. Open your Vercel URL
2. Try to register a new account
3. Login with credentials
4. Test patient dashboard

### 4. Admin Flow Testing

1. Login as admin
2. Create a doctor profile
3. Set working hours
4. Add a leave day
5. Verify notifications

### 5. Patient Flow Testing

1. Login as patient
2. Search for doctors
3. Book an appointment
4. Submit symptoms
5. Verify email confirmation
6. Check pre-visit AI summary

### 6. Doctor Flow Testing

1. Login as doctor
2. View appointments
3. Review patient symptoms
4. Add post-visit notes
5. Verify post-visit summary generated

### 7. Integration Testing

- [ ] Email notifications delivered
- [ ] Calendar events created (if configured)
- [ ] Background jobs running
- [ ] LLM summaries generated
- [ ] Database queries performing well

---

## Monitoring & Maintenance

### Application Monitoring

**Railway Metrics:**
- CPU usage
- Memory usage
- Request count
- Response times
- Error rates

**Vercel Analytics:**
- Page views
- Load times
- Bounce rates

### Log Monitoring

**View Railway Logs:**
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# View logs
railway logs
```

**Log Levels:**
- INFO: Normal operations
- WARNING: Potential issues
- ERROR: Failed operations
- CRITICAL: System failures

### Database Monitoring

**Metrics to Track:**
- Connection pool usage
- Query performance
- Table sizes
- Index usage
- Lock contention

**Railway PostgreSQL Metrics:**
- Available in Railway dashboard
- Set up alerts for high usage

### Email Delivery Monitoring

**SendGrid Dashboard:**
- Delivery rate
- Bounce rate
- Open rate (if tracking enabled)
- Failed notifications

**Application Metrics:**
```sql
-- Check notification status
SELECT 
  notification_type,
  status,
  COUNT(*) as count
FROM notifications
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY notification_type, status;
```

### Performance Optimization

**Database Optimization:**
```sql
-- Check slow queries
SELECT query, mean_exec_time, calls
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 10;

-- Vacuum and analyze
VACUUM ANALYZE;
```

**Application Optimization:**
- Enable Redis caching for frequently accessed data
- Add database connection pooling
- Implement CDN for static assets
- Enable compression

### Backup Strategy

**Database Backups:**
- Railway provides automatic daily backups
- Manual backups before major changes
- Test restore procedures monthly

**Code Backups:**
- Git repository (already backed up on GitHub)
- Tag releases: `git tag v1.0.0`

### Security Updates

**Regular Maintenance:**
```bash
# Update backend dependencies
pip list --outdated
pip install --upgrade package-name

# Update frontend dependencies
npm outdated
npm update

# Security audit
npm audit
pip-audit
```

### Scaling Considerations

**Horizontal Scaling:**
- Railway supports multiple instances
- Add load balancer
- Use Redis for session storage

**Vertical Scaling:**
- Upgrade Railway plan for more resources
- Optimize database queries
- Implement caching strategy

### Disaster Recovery

**Backup Plan:**
1. Database: Restore from Railway backup
2. Code: Revert to previous git commit
3. Secrets: Store securely in password manager

**Recovery Procedure:**
1. Identify issue from logs
2. Rollback deployment if needed
3. Restore database if corrupted
4. Verify functionality
5. Post-mortem analysis

### Troubleshooting Common Issues

**Backend Won't Start:**
```bash
# Check Railway logs
railway logs

# Common issues:
# - Missing environment variables
# - Database connection failed
# - Port binding error
```

**Frontend Build Fails:**
```bash
# Check Vercel build logs
# Common issues:
# - API URL not set
# - Node version mismatch
# - Dependency conflicts
```

**Database Connection Issues:**
```bash
# Verify connection string
# Check IP whitelist
# Verify SSL certificate
# Test connection locally
```

**Email Not Sending:**
```bash
# Check SendGrid API key
# Verify sender email
# Check notification table for failures
# Review retry queue
```

---

## Additional Resources

### Documentation Links
- Railway Docs: https://docs.railway.app
- Vercel Docs: https://vercel.com/docs
- FastAPI Docs: https://fastapi.tiangolo.com
- React Docs: https://react.dev

### Support Channels
- Railway Discord: https://discord.gg/railway
- Vercel Support: support@vercel.com
- Project Issues: GitHub Issues

### Monitoring Tools
- Sentry: Error tracking
- Datadog: Application monitoring
- LogRocket: Frontend monitoring
- UptimeRobot: Uptime monitoring

---

## Deployment Checklist Summary

### Pre-Launch
- [ ] All tests passing locally
- [ ] Environment variables configured
- [ ] Security audit completed
- [ ] Performance testing done
- [ ] Backup strategy in place

### Launch
- [ ] Backend deployed and healthy
- [ ] Frontend deployed and accessible
- [ ] Database initialized with admin user
- [ ] DNS configured (if custom domain)
- [ ] SSL certificates active

### Post-Launch
- [ ] Monitoring tools configured
- [ ] Log aggregation working
- [ ] Backup verification complete
- [ ] User acceptance testing done
- [ ] Documentation updated

### Ongoing
- [ ] Weekly log review
- [ ] Monthly security updates
- [ ] Quarterly performance review
- [ ] Bi-annual disaster recovery test

---

## Conclusion

Your Healthcare Appointment Manager is now deployed! Monitor the application closely in the first few days and be ready to respond to any issues. Regularly review logs, update dependencies, and optimize performance based on usage patterns.

For questions or issues, refer to the main README.md and SYSTEM_DESIGN.md documentation.
