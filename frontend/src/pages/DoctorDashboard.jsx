import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { appointmentAPI } from '../services/api';
import { format } from 'date-fns';

function DoctorDashboard({ user, onLogout }) {
  const [appointments, setAppointments] = useState([]);
  const [filter, setFilter] = useState('all'); // all, upcoming, completed
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchAppointments();
  }, []);

  const fetchAppointments = async () => {
    try {
      const response = await appointmentAPI.getMyAppointments();
      setAppointments(response.data);
    } catch (err) {
      setError('Failed to load appointments');
    } finally {
      setLoading(false);
    }
  };

  const getFilteredAppointments = () => {
    const now = new Date();
    switch (filter) {
      case 'upcoming':
        return appointments.filter(
          (apt) =>
            new Date(apt.appointment_datetime) >= now &&
            (apt.status === 'confirmed' || apt.status === 'pending')
        );
      case 'completed':
        return appointments.filter((apt) => apt.status === 'completed');
      default:
        return appointments;
    }
  };

  const getStatusClass = (status) => {
    const statusMap = {
      confirmed: 'confirmed',
      pending: 'pending',
      completed: 'completed',
      cancelled: 'cancelled',
      no_show: 'cancelled'
    };
    return statusMap[status] || 'pending';
  };

  const filteredAppointments = getFilteredAppointments();

  return (
    <div>
      <nav>
        <h1>Healthcare Manager - Doctor Portal</h1>
        <div>
          <span style={{ marginRight: '1rem', color: 'white' }}>
            Dr. {user.full_name}
          </span>
          <button onClick={onLogout}>Logout</button>
        </div>
      </nav>

      <div className="container">
        <div className="card">
          <h2>My Appointments</h2>
          <div style={{ marginBottom: '1rem' }}>
            <button
              onClick={() => setFilter('all')}
              className={filter === 'all' ? 'btn btn-primary' : 'btn btn-secondary'}
              style={{ marginRight: '0.5rem' }}
            >
              All
            </button>
            <button
              onClick={() => setFilter('upcoming')}
              className={filter === 'upcoming' ? 'btn btn-primary' : 'btn btn-secondary'}
              style={{ marginRight: '0.5rem' }}
            >
              Upcoming
            </button>
            <button
              onClick={() => setFilter('completed')}
              className={filter === 'completed' ? 'btn btn-primary' : 'btn btn-secondary'}
            >
              Completed
            </button>
          </div>

          {loading && <div className="loading">Loading appointments...</div>}
          {error && <div className="error-message">{error}</div>}

          {!loading && filteredAppointments.length === 0 && (
            <p>No appointments found.</p>
          )}

          <div className="appointment-list">
            {filteredAppointments.map((appointment) => (
              <div key={appointment.id} className="appointment-item">
                <div className="date-time">
                  {format(new Date(appointment.appointment_datetime), 'PPpp')}
                </div>
                <p>
                  <strong>Patient:</strong> {appointment.patient_name}
                </p>
                {appointment.patient_phone && (
                  <p>
                    <strong>Phone:</strong> {appointment.patient_phone}
                  </p>
                )}
                {appointment.chief_complaint && (
                  <p>
                    <strong>Chief Complaint:</strong> {appointment.chief_complaint}
                  </p>
                )}
                <p>
                  <span className={`status ${getStatusClass(appointment.status)}`}>
                    {appointment.status.replace('_', ' ').toUpperCase()}
                  </span>
                  {appointment.urgency_level && (
                    <span className={`urgency-badge ${appointment.urgency_level}`}>
                      {appointment.urgency_level} Urgency
                    </span>
                  )}
                </p>
                <Link
                  to={`/doctor/appointment/${appointment.id}`}
                  className="btn btn-primary"
                  style={{ marginTop: '0.5rem' }}
                >
                  View Details & Notes
                </Link>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h2>Statistics</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
            <div style={{ padding: '1rem', background: '#e3f2fd', borderRadius: '4px', textAlign: 'center' }}>
              <h3 style={{ margin: 0, color: '#1976d2' }}>{appointments.length}</h3>
              <p style={{ margin: '0.5rem 0 0 0' }}>Total Appointments</p>
            </div>
            <div style={{ padding: '1rem', background: '#fff3cd', borderRadius: '4px', textAlign: 'center' }}>
              <h3 style={{ margin: 0, color: '#856404' }}>
                {appointments.filter((a) => a.status === 'confirmed').length}
              </h3>
              <p style={{ margin: '0.5rem 0 0 0' }}>Confirmed</p>
            </div>
            <div style={{ padding: '1rem', background: '#d4edda', borderRadius: '4px', textAlign: 'center' }}>
              <h3 style={{ margin: 0, color: '#155724' }}>
                {appointments.filter((a) => a.status === 'completed').length}
              </h3>
              <p style={{ margin: '0.5rem 0 0 0' }}>Completed</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default DoctorDashboard;
