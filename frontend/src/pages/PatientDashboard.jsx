import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { appointmentAPI } from '../services/api';
import { format } from 'date-fns';

function PatientDashboard({ user, onLogout }) {
  const [appointments, setAppointments] = useState([]);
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

  return (
    <div>
      <nav>
        <h1>Healthcare Manager - Patient Portal</h1>
        <div>
          <span style={{ marginRight: '1rem', color: 'white' }}>
            Welcome, {user.full_name}
          </span>
          <button onClick={onLogout}>Logout</button>
        </div>
      </nav>

      <div className="container">
        <div className="card">
          <h2>My Dashboard</h2>
          <Link to="/patient/book" className="btn btn-primary">
            Book New Appointment
          </Link>
        </div>

        <div className="card">
          <h2>My Appointments</h2>
          {loading && <div className="loading">Loading appointments...</div>}
          {error && <div className="error-message">{error}</div>}

          {!loading && appointments.length === 0 && (
            <p>No appointments yet. Book your first appointment!</p>
          )}

          <div className="appointment-list">
            {appointments.map((appointment) => (
              <div key={appointment.id} className="appointment-item">
                <div className="date-time">
                  {format(new Date(appointment.appointment_datetime), 'PPpp')}
                </div>
                <p>
                  <strong>Doctor:</strong> Dr. {appointment.doctor_name}
                </p>
                <p>
                  <strong>Specialization:</strong> {appointment.doctor_specialization}
                </p>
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
                  to={`/patient/appointment/${appointment.id}`}
                  className="btn btn-secondary"
                  style={{ marginTop: '0.5rem' }}
                >
                  View Details
                </Link>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default PatientDashboard;
