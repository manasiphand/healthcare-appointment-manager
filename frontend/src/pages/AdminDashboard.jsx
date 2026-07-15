import React, { useState } from 'react';
import { doctorAPI } from '../services/api';

function AdminDashboard({ user, onLogout }) {
  const [showForm, setShowForm] = useState(false);
  const [showLeaveForm, setShowLeaveForm] = useState(false);
  const [selectedDoctorForLeave, setSelectedDoctorForLeave] = useState('');
  const [doctors, setDoctors] = useState([]);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  
  const [doctorForm, setDoctorForm] = useState({
    email: '',
    password: '',
    full_name: '',
    phone: '',
    specialization: '',
    qualification: '',
    experience_years: '',
    consultation_fee: '',
    bio: '',
    slot_duration_minutes: 30,
    schedules: [
      { day_of_week: 'monday', start_time: '09:00', end_time: '17:00' },
    ],
  });

  const [leaveForm, setLeaveForm] = useState({
    leave_date: '',
    reason: '',
  });

  const daysOfWeek = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];

  const handleDoctorFormChange = (e) => {
    setDoctorForm({
      ...doctorForm,
      [e.target.name]: e.target.value,
    });
  };

  const addSchedule = () => {
    setDoctorForm({
      ...doctorForm,
      schedules: [
        ...doctorForm.schedules,
        { day_of_week: 'monday', start_time: '09:00', end_time: '17:00' },
      ],
    });
  };

  const removeSchedule = (index) => {
    setDoctorForm({
      ...doctorForm,
      schedules: doctorForm.schedules.filter((_, i) => i !== index),
    });
  };

  const updateSchedule = (index, field, value) => {
    const updatedSchedules = doctorForm.schedules.map((schedule, i) =>
      i === index ? { ...schedule, [field]: value } : schedule
    );
    setDoctorForm({ ...doctorForm, schedules: updatedSchedules });
  };

  const handleCreateDoctor = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    try {
      await doctorAPI.create(doctorForm);
      setSuccess('Doctor profile created successfully!');
      setShowForm(false);
      // Reset form
      setDoctorForm({
        email: '',
        password: '',
        full_name: '',
        phone: '',
        specialization: '',
        qualification: '',
        experience_years: '',
        consultation_fee: '',
        bio: '',
        slot_duration_minutes: 30,
        schedules: [
          { day_of_week: 'monday', start_time: '09:00', end_time: '17:00' },
        ],
      });
      fetchDoctors();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create doctor profile');
    }
  };

  const fetchDoctors = async () => {
    try {
      const response = await doctorAPI.search('');
      setDoctors(response.data);
    } catch (err) {
      console.error('Failed to fetch doctors');
    }
  };

  const handleAddLeave = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    try {
      await doctorAPI.addLeave(selectedDoctorForLeave, {
        doctor_id: parseInt(selectedDoctorForLeave),
        ...leaveForm,
      });
      setSuccess('Leave added successfully! Affected patients have been notified.');
      setShowLeaveForm(false);
      setLeaveForm({ leave_date: '', reason: '' });
      setSelectedDoctorForLeave('');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to add leave');
    }
  };

  React.useEffect(() => {
    fetchDoctors();
  }, []);

  return (
    <div>
      <nav>
        <h1>Healthcare Manager - Admin Portal</h1>
        <div>
          <span style={{ marginRight: '1rem', color: 'white' }}>
            Admin: {user.full_name}
          </span>
          <button onClick={onLogout}>Logout</button>
        </div>
      </nav>

      <div className="container">
        <div className="card">
          <h2>Admin Dashboard</h2>
          {error && <div className="error-message">{error}</div>}
          {success && <div className="success-message">{success}</div>}
          
          <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
            <button
              onClick={() => setShowForm(!showForm)}
              className="btn btn-primary"
            >
              {showForm ? 'Cancel' : 'Create New Doctor'}
            </button>
            <button
              onClick={() => setShowLeaveForm(!showLeaveForm)}
              className="btn btn-secondary"
            >
              {showLeaveForm ? 'Cancel' : 'Manage Doctor Leave'}
            </button>
          </div>
        </div>

        {showForm && (
          <div className="card">
            <h2>Create Doctor Profile</h2>
            <form onSubmit={handleCreateDoctor}>
              <div className="form-group">
                <label>Full Name *</label>
                <input
                  type="text"
                  name="full_name"
                  value={doctorForm.full_name}
                  onChange={handleDoctorFormChange}
                  required
                />
              </div>

              <div className="form-group">
                <label>Email *</label>
                <input
                  type="email"
                  name="email"
                  value={doctorForm.email}
                  onChange={handleDoctorFormChange}
                  required
                />
              </div>

              <div className="form-group">
                <label>Password *</label>
                <input
                  type="password"
                  name="password"
                  value={doctorForm.password}
                  onChange={handleDoctorFormChange}
                  required
                  minLength={8}
                />
              </div>

              <div className="form-group">
                <label>Phone</label>
                <input
                  type="tel"
                  name="phone"
                  value={doctorForm.phone}
                  onChange={handleDoctorFormChange}
                />
              </div>

              <div className="form-group">
                <label>Specialization *</label>
                <input
                  type="text"
                  name="specialization"
                  value={doctorForm.specialization}
                  onChange={handleDoctorFormChange}
                  required
                  placeholder="e.g., Cardiology, Dermatology"
                />
              </div>

              <div className="form-group">
                <label>Qualification</label>
                <input
                  type="text"
                  name="qualification"
                  value={doctorForm.qualification}
                  onChange={handleDoctorFormChange}
                  placeholder="e.g., MBBS, MD"
                />
              </div>

              <div className="form-group">
                <label>Experience (Years)</label>
                <input
                  type="number"
                  name="experience_years"
                  value={doctorForm.experience_years}
                  onChange={handleDoctorFormChange}
                  min="0"
                />
              </div>

              <div className="form-group">
                <label>Consultation Fee</label>
                <input
                  type="number"
                  name="consultation_fee"
                  value={doctorForm.consultation_fee}
                  onChange={handleDoctorFormChange}
                  min="0"
                  placeholder="Amount in currency"
                />
              </div>

              <div className="form-group">
                <label>Slot Duration (Minutes)</label>
                <input
                  type="number"
                  name="slot_duration_minutes"
                  value={doctorForm.slot_duration_minutes}
                  onChange={handleDoctorFormChange}
                  min="15"
                  step="15"
                />
              </div>

              <div className="form-group">
                <label>Bio</label>
                <textarea
                  name="bio"
                  value={doctorForm.bio}
                  onChange={handleDoctorFormChange}
                  placeholder="Brief description about the doctor"
                />
              </div>

              <h3>Working Hours</h3>
              {doctorForm.schedules.map((schedule, index) => (
                <div key={index} className="symptom-item">
                  <div className="form-group">
                    <label>Day of Week</label>
                    <select
                      value={schedule.day_of_week}
                      onChange={(e) =>
                        updateSchedule(index, 'day_of_week', e.target.value)
                      }
                    >
                      {daysOfWeek.map((day) => (
                        <option key={day} value={day}>
                          {day.charAt(0).toUpperCase() + day.slice(1)}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="form-group">
                    <label>Start Time</label>
                    <input
                      type="time"
                      value={schedule.start_time}
                      onChange={(e) => updateSchedule(index, 'start_time', e.target.value)}
                    />
                  </div>

                  <div className="form-group">
                    <label>End Time</label>
                    <input
                      type="time"
                      value={schedule.end_time}
                      onChange={(e) => updateSchedule(index, 'end_time', e.target.value)}
                    />
                  </div>

                  {doctorForm.schedules.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeSchedule(index)}
                      className="btn btn-danger"
                    >
                      Remove Day
                    </button>
                  )}
                </div>
              ))}

              <button type="button" onClick={addSchedule} className="btn btn-secondary">
                Add Another Day
              </button>

              <div style={{ marginTop: '1.5rem' }}>
                <button type="submit" className="btn btn-success">
                  Create Doctor Profile
                </button>
              </div>
            </form>
          </div>
        )}

        {showLeaveForm && (
          <div className="card">
            <h2>Add Doctor Leave</h2>
            <form onSubmit={handleAddLeave}>
              <div className="form-group">
                <label>Select Doctor *</label>
                <select
                  value={selectedDoctorForLeave}
                  onChange={(e) => setSelectedDoctorForLeave(e.target.value)}
                  required
                >
                  <option value="">-- Select Doctor --</option>
                  {doctors.map((doctor) => (
                    <option key={doctor.id} value={doctor.id}>
                      Dr. {doctor.full_name} - {doctor.specialization}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Leave Date *</label>
                <input
                  type="date"
                  value={leaveForm.leave_date}
                  onChange={(e) =>
                    setLeaveForm({ ...leaveForm, leave_date: e.target.value })
                  }
                  required
                  min={new Date().toISOString().split('T')[0]}
                />
              </div>

              <div className="form-group">
                <label>Reason</label>
                <textarea
                  value={leaveForm.reason}
                  onChange={(e) =>
                    setLeaveForm({ ...leaveForm, reason: e.target.value })
                  }
                  placeholder="Optional: Reason for leave"
                />
              </div>

              <button type="submit" className="btn btn-primary">
                Add Leave & Notify Patients
              </button>
            </form>
          </div>
        )}

        <div className="card">
          <h2>Registered Doctors</h2>
          {doctors.length === 0 && <p>No doctors registered yet.</p>}
          <div className="doctor-grid">
            {doctors.map((doctor) => (
              <div key={doctor.id} className="doctor-card">
                <h3>Dr. {doctor.full_name}</h3>
                <p className="specialization">{doctor.specialization}</p>
                {doctor.qualification && <p>{doctor.qualification}</p>}
                {doctor.experience_years && (
                  <p>{doctor.experience_years} years experience</p>
                )}
                {doctor.consultation_fee && (
                  <p>Fee: ₹{doctor.consultation_fee}</p>
                )}
                <p>Slot Duration: {doctor.slot_duration_minutes} min</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default AdminDashboard;
