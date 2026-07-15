# Testing Guide
## Healthcare Appointment Manager

Comprehensive testing guide for validating all features and edge cases.

---

## Table of Contents
1. [Unit Testing Strategy](#unit-testing-strategy)
2. [Manual Testing Scenarios](#manual-testing-scenarios)
3. [API Testing](#api-testing)
4. [Database Testing](#database-testing)
5. [Security Testing](#security-testing)
6. [Performance Testing](#performance-testing)
7. [Integration Testing](#integration-testing)

---

## Unit Testing Strategy

### Backend Tests (Future Enhancement)

Create `backend/tests/` directory with:

```python
# tests/test_auth.py
import pytest
from app.core.security import verify_password, get_password_hash

def test_password_hashing():
    password = "testpass123"
    hashed = get_password_hash(password)
    assert verify_password(password, hashed)
    assert not verify_password("wrongpass", hashed)

# tests/test_appointments.py
def test_double_booking_prevention():
    # Test that booking same slot twice fails
    pass

# tests/test_doctor_leave.py
def test_leave_conflict_detection():
    # Test that existing appointments are cancelled
    pass
```

### Frontend Tests (Future Enhancement)

```javascript
// src/__tests__/Login.test.jsx
import { render, screen } from '@testing-library/react';
import Login from '../pages/Login';

test('renders login form', () => {
  render(<Login />);
  expect(screen.getByText('Login to Healthcare Manager')).toBeInTheDocument();
});
```

---

## Manual Testing Scenarios

### Scenario 1: Admin Workflow

**Objective:** Verify admin can manage doctors and leaves

**Steps:**
1. Navigate to http://localhost:3000
2. Login as admin (`admin@test.com` / `admin123`)
3. Click "Create New Doctor"
4. Fill form:
   - Full Name: Dr. Sarah Johnson
   - Email: sarah@hospital.com
   - Password: doctor123
   - Specialization: Dermatology
   - Qualification: MBBS, MD
   - Experience: 8 years
   - Consultation Fee: 800
   - Slot Duration: 30 minutes
5. Add schedule:
   - Monday: 09:00 - 17:00
   - Tuesday: 09:00 - 17:00
   - Wednesday: 09:00 - 17:00
6. Click "Create Doctor Profile"

**Expected Results:**
- ✅ Success message appears
- ✅ Doctor appears in "Registered Doctors" section
- ✅ Doctor can login with provided credentials

**Add Doctor Leave:**
1. Click "Manage Doctor Leave"
2. Select Dr. Sarah Johnson
3. Choose tomorrow's date
4. Reason: "Medical Conference"
5. Click "Add Leave & Notify Patients"

**Expected Results:**
- ✅ Leave added successfully
- ✅ If appointments exist, patients notified
- ✅ Slots unavailable for that date

---

### Scenario 2: Patient Registration and Booking

**Objective:** Verify patient can register, search doctors, and book appointments

**Steps:**

1. **Register:**
   - Logout from admin
   - Click "Register here"
   - Fill form:
     - Name: Alice Brown
     - Email: alice@email.com
     - Phone: +1234567890
     - Password: patient123
   - Click "Register"

**Expected Results:**
- ✅ Redirect to patient dashboard
- ✅ Welcome message shows "Alice Brown"

2. **Search Doctors:**
   - Click "Book New Appointment"
   - Enter specialization: "Dermatology"
   - Click "Search Doctors"

**Expected Results:**
- ✅ Dr. Sarah Johnson appears
- ✅ Shows specialization, experience, fee
- ✅ "Select Doctor" button available

3. **Book Appointment:**
   - Click "Select Doctor"
   - Choose tomorrow's date (if not on leave)
   - Select available time slot (e.g., 10:00 AM)
   - Click slot to select
   - Click "Continue to Symptoms"

**Expected Results:**
- ✅ Proceeds to symptoms page
- ✅ Selected doctor and time shown

4. **Add Symptoms:**
   - Symptom Name: "Skin Rash"
   - Description: "Red itchy rash on arms"
   - Duration: "5 days"
   - Severity: "Moderate"
   - Click "Add Another Symptom" (optional)
   - Add second symptom if desired
   - Click "Confirm Appointment"

**Expected Results:**
- ✅ Booking confirmation message
- ✅ Redirects to dashboard
- ✅ Appointment appears in list
- ✅ Shows urgency level (Low/Medium/High)
- ✅ Email confirmation sent (if configured)

5. **View Appointment Details:**
   - Click "View Details" on appointment
   - Review information

**Expected Results:**
- ✅ Shows appointment date/time
- ✅ Shows doctor details
- ✅ Displays symptoms entered
- ✅ Shows AI-generated pre-visit summary
- ✅ Shows suggested questions for doctor
- ✅ "Cancel Appointment" button available

---

### Scenario 3: Doctor Workflow

**Objective:** Verify doctor can view appointments and add notes

**Steps:**

1. **Login as Doctor:**
   - Logout from patient account
   - Login: sarah@hospital.com / doctor123

**Expected Results:**
- ✅ Redirects to doctor dashboard
- ✅ Shows "Dr. Sarah Johnson"

2. **View Appointments:**
   - Click "Upcoming" filter

**Expected Results:**
- ✅ Shows Alice Brown's appointment
- ✅ Shows appointment time
- ✅ Shows urgency level indicator
- ✅ Shows chief complaint

3. **Review Pre-Visit Summary:**
   - Click "View Details & Notes"
   - Scroll to "Patient Symptoms" section
   - Review "AI Pre-Visit Summary"

**Expected Results:**
- ✅ Shows urgency level badge
- ✅ Shows chief complaint
- ✅ Shows AI-generated summary
- ✅ Shows suggested questions

4. **Add Post-Visit Notes:**
   - Click "Add Post-Visit Notes"
   - Diagnosis: "Contact Dermatitis"
   - Clinical Notes: "Patient presents with allergic reaction. Prescribed antihistamine and topical cream."
   - Add Prescription:
     - Medication: Cetirizine
     - Dosage: 10mg
     - Frequency: Once daily
     - Duration: 7 days
     - Instructions: Take at bedtime
   - Add another prescription:
     - Medication: Hydrocortisone Cream
     - Dosage: 1%
     - Frequency: Twice daily
     - Duration: 14 days
     - Instructions: Apply to affected area
   - Click "Save Post-Visit Notes"

**Expected Results:**
- ✅ Success message appears
- ✅ Status changes to "Completed"
- ✅ AI-generated patient-friendly summary appears
- ✅ Prescriptions listed clearly

---

### Scenario 4: Double-Booking Prevention

**Objective:** Verify system prevents two patients from booking the same slot

**Preparation:**
- Register second patient: bob@email.com / patient123
- Login as Alice (alice@email.com)

**Steps:**

1. **First Patient (Alice):**
   - Start booking with Dr. Sarah Johnson
   - Select tomorrow at 10:00 AM
   - Fill symptoms
   - **WAIT** before confirming (to simulate slow user)

2. **Second Patient (Bob):**
   - In different browser/incognito window
   - Login as Bob
   - Try to book same doctor, same time (tomorrow 10:00 AM)

**Expected Results:**
- ✅ While Alice holds slot (5 min window), Bob sees slot as unavailable
- ✅ If Alice completes booking, Bob cannot book that slot
- ✅ Error message: "Slot already booked" or slot shows as unavailable

3. **Alice Abandons Booking:**
   - Don't complete Alice's booking
   - Wait 5+ minutes for hold to expire

**Expected Results:**
- ✅ Slot becomes available again for Bob
- ✅ Bob can now book the slot

**Database Verification:**
```sql
SELECT 
  id, patient_id, appointment_datetime, status, held_until
FROM appointments
WHERE doctor_id = 1 AND DATE(appointment_datetime) = CURRENT_DATE + 1
ORDER BY appointment_datetime;
```

---

### Scenario 5: Leave Conflict Handling

**Objective:** Verify patients are notified when doctor takes leave

**Steps:**

1. **Patient Books Appointment:**
   - Login as patient
   - Book appointment with Dr. Sarah Johnson for specific date
   - Note the date

2. **Admin Adds Leave:**
   - Login as admin
   - Go to "Manage Doctor Leave"
   - Select Dr. Sarah Johnson
   - Choose the SAME date as patient's appointment
   - Reason: "Emergency leave"
   - Click "Add Leave & Notify Patients"

**Expected Results:**
- ✅ Success message: "Leave added successfully! Affected patients have been notified."
- ✅ Email sent to patient about cancellation
- ✅ Calendar event deleted (if configured)

3. **Verify Cancellation:**
   - Login as patient
   - Check dashboard

**Expected Results:**
- ✅ Appointment status shows "CANCELLED"
- ✅ Cannot view as active appointment

**Database Verification:**
```sql
SELECT * FROM doctor_leaves WHERE doctor_id = 1;
SELECT * FROM appointments WHERE doctor_id = 1 AND status = 'cancelled';
SELECT * FROM notifications WHERE notification_type = 'doctor_leave_notification';
```

---

## API Testing

### Using cURL

```bash
# 1. Register User
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "api@test.com",
    "password": "test123456",
    "full_name": "API Test User",
    "role": "patient"
  }'

# 2. Login
curl -X POST http://localhost:8000/api/v1/auth/login-json \
  -H "Content-Type: application/json" \
  -d '{
    "email": "api@test.com",
    "password": "test123456"
  }'

# Save the access_token from response

# 3. Search Doctors
curl -X GET "http://localhost:8000/api/v1/doctors/search?specialization=cardiology" \
  -H "Authorization: Bearer YOUR_TOKEN"

# 4. Get Available Slots
curl -X GET "http://localhost:8000/api/v1/appointments/doctors/1/available-slots?date=2024-12-25" \
  -H "Authorization: Bearer YOUR_TOKEN"

# 5. Book Appointment
curl -X POST http://localhost:8000/api/v1/appointments/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "doctor_id": 1,
    "appointment_datetime": "2024-12-25T10:00:00",
    "symptoms": [{
      "symptom_name": "Headache",
      "description": "Severe headache",
      "duration": "2 days",
      "severity": "moderate"
    }]
  }'
```

### Using Postman

1. Import collection (create JSON):
2. Set environment variables
3. Test all endpoints
4. Verify responses

---

## Database Testing

### Verify Data Integrity

```sql
-- Check user roles
SELECT role, COUNT(*) FROM users GROUP BY role;

-- Check appointment statuses
SELECT status, COUNT(*) FROM appointments GROUP BY status;

-- Check foreign key relationships
SELECT 
  a.id, 
  a.patient_id, 
  u.full_name as patient_name,
  a.doctor_id,
  d.user_id,
  u2.full_name as doctor_name
FROM appointments a
JOIN users u ON a.patient_id = u.id
JOIN doctors d ON a.doctor_id = d.id
JOIN users u2 ON d.user_id = u2.id;

-- Check for orphaned records
SELECT * FROM appointments WHERE patient_id NOT IN (SELECT id FROM users);
SELECT * FROM appointments WHERE doctor_id NOT IN (SELECT id FROM doctors);
```

### Test Constraints

```sql
-- Try to create duplicate email (should fail)
INSERT INTO users (email, hashed_password, full_name, role) 
VALUES ('admin@test.com', 'hash', 'Duplicate', 'patient');
-- Expected: ERROR - duplicate key value

-- Try to book overlapping appointment (should fail via application logic)
-- Handled by application, not database constraint
```

---

## Security Testing

### Authentication Tests

1. **Try accessing protected endpoints without token:**
```bash
curl -X GET http://localhost:8000/api/v1/appointments/my-appointments
# Expected: 401 Unauthorized
```

2. **Try accessing with invalid token:**
```bash
curl -X GET http://localhost:8000/api/v1/appointments/my-appointments \
  -H "Authorization: Bearer invalid_token_here"
# Expected: 401 Unauthorized
```

3. **Try accessing doctor endpoint as patient:**
```bash
# Login as patient, try to create doctor
curl -X POST http://localhost:8000/api/v1/doctors/ \
  -H "Authorization: Bearer PATIENT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{...}'
# Expected: 403 Forbidden
```

### SQL Injection Tests

Try malicious inputs:
```bash
# Login with SQL injection attempt
curl -X POST http://localhost:8000/api/v1/auth/login-json \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@test.com OR 1=1--",
    "password": "anything"
  }'
# Expected: 401 Unauthorized (NOT successful login)
```

### XSS Tests

Try script injection in forms:
- Symptom description: `<script>alert('XSS')</script>`
- Expected: Properly escaped/sanitized

---

## Performance Testing

### Load Testing

**Tool:** Apache Bench or Locust

```bash
# Install Apache Bench
# apt-get install apache2-utils (Linux)
# brew install ab (Mac)

# Test health endpoint
ab -n 1000 -c 10 http://localhost:8000/health

# Test search endpoint (requires auth token)
ab -n 100 -c 5 -H "Authorization: Bearer TOKEN" \
  http://localhost:8000/api/v1/doctors/search
```

### Database Performance

```sql
-- Check query performance
EXPLAIN ANALYZE 
SELECT * FROM appointments 
WHERE doctor_id = 1 AND appointment_datetime > NOW()
ORDER BY appointment_datetime;

-- Should use index on (doctor_id, appointment_datetime)
```

### Concurrent Booking Test

Simulate 10 users booking same slot:
- Use tool like Locust or JMeter
- Configure 10 concurrent requests
- Target same doctor and time
- Expected: Only 1 succeeds, 9 get "slot unavailable"

---

## Integration Testing

### Email Integration

**If SendGrid configured:**
1. Book appointment
2. Check SendGrid dashboard for delivery
3. Verify email received
4. Check notification table status

**Without SendGrid:**
- Check backend logs for email content
- Verify notification record created

### LLM Integration

**If OpenAI configured:**
1. Book appointment with symptoms
2. Verify pre-visit summary generated
3. Check urgency level assigned correctly
4. Add post-visit notes
5. Verify patient-friendly summary generated

**Without OpenAI:**
- Verify fallback summaries used
- System continues to work normally

### Calendar Integration

**If Google Calendar configured:**
1. Book appointment
2. Check Google Calendar for event
3. Cancel appointment
4. Verify event deleted

**Without Calendar:**
- System works normally
- No calendar events created

---

## Test Checklist

### Core Functionality
- [ ] User registration (all roles)
- [ ] Login/logout
- [ ] Password hashing
- [ ] JWT token generation/validation
- [ ] Doctor creation by admin
- [ ] Doctor schedule management
- [ ] Doctor search by specialization
- [ ] Available slots calculation
- [ ] Appointment booking
- [ ] Symptom submission
- [ ] Pre-visit AI summary
- [ ] Post-visit notes
- [ ] Prescription management
- [ ] Post-visit AI summary
- [ ] Appointment cancellation
- [ ] Doctor leave management
- [ ] Leave conflict detection

### Edge Cases
- [ ] Double-booking prevention
- [ ] Slot hold expiration
- [ ] Concurrent booking attempts
- [ ] Invalid date selections
- [ ] Past date booking attempts
- [ ] Booking on doctor leave day
- [ ] Empty symptom submission
- [ ] Very long text inputs
- [ ] Special characters in inputs
- [ ] Invalid email formats
- [ ] Weak passwords
- [ ] Duplicate email registration

### Security
- [ ] Unauthorized endpoint access
- [ ] Role-based access control
- [ ] SQL injection prevention
- [ ] XSS prevention
- [ ] CSRF protection (for forms)
- [ ] Password minimum length
- [ ] Token expiration
- [ ] Secure password storage

### Performance
- [ ] Page load times < 3s
- [ ] API response times < 500ms
- [ ] Concurrent user handling
- [ ] Database query optimization
- [ ] Large dataset handling

### Integration
- [ ] Email delivery
- [ ] Email retry mechanism
- [ ] LLM summary generation
- [ ] LLM failure handling
- [ ] Calendar event creation
- [ ] Calendar event updates
- [ ] Background job execution

---

## Regression Testing

Before deployment, test:
1. All manual scenarios above
2. Core API endpoints
3. Database migrations
4. Environment variable changes
5. Dependency updates

---

## Bug Reporting Template

When finding bugs, report with:

```markdown
**Title:** Brief description

**Environment:**
- OS: Windows/Mac/Linux
- Browser: Chrome 120
- Backend: Python 3.11
- Frontend: Node 18

**Steps to Reproduce:**
1. Login as patient
2. Search for doctor
3. Click book appointment
4. Error appears

**Expected Behavior:**
Should proceed to date selection

**Actual Behavior:**
Error: "Doctor not found"

**Screenshots:**
[Attach screenshot]

**Additional Context:**
- Happens only with certain doctors
- Works in development, fails in production
```

---

## Conclusion

Thorough testing ensures a reliable healthcare system. Focus on:
- ✅ Critical patient safety features
- ✅ Data integrity
- ✅ Security vulnerabilities
- ✅ Performance under load

Test regularly, especially after:
- Code changes
- Dependency updates
- Database migrations
- Configuration changes
