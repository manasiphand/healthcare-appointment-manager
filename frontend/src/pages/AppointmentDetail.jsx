import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { appointmentAPI } from '../services/api';
import { format } from 'date-fns';

function AppointmentDetail({ user, onLogout }) {
  const { id } = useParams();
  const navigate = useNavigate();
  const [appointment, setAppointment] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showPostVisitForm, setShowPostVisitForm] = useState(false);
  const [postVisitData, setPostVisitData] = useState({
    diagnosis: '',
    clinical_notes: '',
    prescriptions: [
      { medication_name: '', dosage: '', frequency: '', duration: '', instructions: '' },
    ],
  });

  useEffect(() => {
    fetchAppointment();
  }, [id]);

  const fetchAppointment = async () => {
    try {
      const response = await appointmentAPI.getById(id);
      setAppointment(response.data);
    } catch (err) {
      setError('Failed to load appointment details');
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async () => {
    if (!window.confirm('Are you sure you want to cancel this appointment?')) {
      return;
    }

    try {
      await appointmentAPI.cancel(id);
      alert('Appointment cancelled successfully');
      navigate(user.role === 'patient' ? '/patient' : '/doctor');
    } catch (err) {
      setError('Failed to cancel appointment');
    }
  };

  const addPrescription = () => {
    setPostVisitData({
      ...postVisitData,
      prescriptions: [
        ...postVisitData.prescriptions,
        { medication_name: '', dosage: '', frequency: '', duration: '', instructions: '' },
      ],
    });
  };

  const removePrescription = (index) => {
    setPostVisitData({
      ...postVisitData,
      prescriptions: postVisitData.prescriptions.filter((_, i) => i !== index),
    });
  };

  const updatePrescription = (index, field, value) => {
    const updatedPrescriptions = postVisitData.prescriptions.map((p, i) =>
      i === index ? { ...p, [field]: value } : p
    );
    setPostVisitData({ ...postVisitData, prescriptions: updatedPrescriptions });
  };

  const submitPostVisitNotes = async () => {
    setError('');
    try {
      const response = await appointmentAPI.addPostVisitNotes(id, postVisitData);
      setAppointment(response.data);
      setShowPostVisitForm(false);
      alert('Post-visit notes saved successfully!');
    } catch (err) {
      setError('Failed to save post-visit notes');
    }
  };

  if (loading) {
    return <div className="loading">Loading appointment details...</div>;
  }

  if (!appointment) {
    return <div className="error-message">Appointment not found</div>;
  }

  return (
    <div>
      <nav>
        <h1>Appointment Details</h1>
        <button onClick={onLogout}>Logout</button>
      </nav>

      <div className="container">
        {error && <div className="error-message">{error}</div>}

        <div className="card">
          <h2>Appointment Information</h2>
          <p>
            <strong>Date & Time:</strong>{' '}
            {format(new Date(appointment.appointment_datetime), 'PPpp')}
          </p>
          <p>
            <strong>Status:</strong>{' '}
            <span className={`status ${appointment.status}`}>
              {appointment.status.replace('_', ' ').toUpperCase()}
            </span>
          </p>

          {user.role === 'patient' && (
            <>
              <p>
                <strong>Doctor:</strong> Dr. {appointment.doctor_name}
              </p>
              <p>
                <strong>Specialization:</strong> {appointment.doctor_specialization}
              </p>
            </>
          )}

          {user.role === 'doctor' && (
            <>
              <p>
                <strong>Patient:</strong> {appointment.patient_name}
              </p>
              <p>
                <strong>Email:</strong> {appointment.patient_email}
              </p>
              {appointment.patient_phone && (
                <p>
                  <strong>Phone:</strong> {appointment.patient_phone}
                </p>
              )}
            </>
          )}

          {appointment.status === 'confirmed' && (
            <button onClick={handleCancel} className="btn btn-danger">
              Cancel Appointment
            </button>
          )}
        </div>

        {/* Pre-visit Information */}
        {appointment.symptoms && appointment.symptoms.length > 0 && (
          <div className="card">
            <h2>Patient Symptoms</h2>
            {appointment.symptoms.map((symptom, index) => (
              <div key={index} style={{ marginBottom: '1rem' }}>
                <p>
                  <strong>{symptom.symptom_name}</strong>
                </p>
                {symptom.description && <p>{symptom.description}</p>}
                {symptom.duration && (
                  <p>
                    <em>Duration: {symptom.duration}</em>
                  </p>
                )}
                {symptom.severity && (
                  <p>
                    <em>Severity: {symptom.severity}</em>
                  </p>
                )}
              </div>
            ))}
          </div>
        )}

        {appointment.pre_visit_summary && (
          <div className="card">
            <h2>AI Pre-Visit Summary</h2>
            {appointment.urgency_level && (
              <p>
                <strong>Urgency Level:</strong>{' '}
                <span className={`urgency-badge ${appointment.urgency_level}`}>
                  {appointment.urgency_level}
                </span>
              </p>
            )}
            {appointment.chief_complaint && (
              <p>
                <strong>Chief Complaint:</strong> {appointment.chief_complaint}
              </p>
            )}
            <pre style={{ whiteSpace: 'pre-wrap', background: '#f8f9fa', padding: '1rem', borderRadius: '4px' }}>
              {appointment.pre_visit_summary}
            </pre>
            {appointment.suggested_questions && (
              <>
                <h3>Suggested Questions:</h3>
                <ul>
                  {JSON.parse(appointment.suggested_questions).map((q, index) => (
                    <li key={index}>{q}</li>
                  ))}
                </ul>
              </>
            )}
          </div>
        )}

        {/* Post-visit Information */}
        {user.role === 'doctor' &&
          appointment.status === 'confirmed' &&
          !appointment.diagnosis &&
          !showPostVisitForm && (
            <div className="card">
              <button
                onClick={() => setShowPostVisitForm(true)}
                className="btn btn-success"
              >
                Add Post-Visit Notes
              </button>
            </div>
          )}

        {showPostVisitForm && (
          <div className="card">
            <h2>Post-Visit Notes</h2>
            <div className="form-group">
              <label>Diagnosis *</label>
              <textarea
                value={postVisitData.diagnosis}
                onChange={(e) =>
                  setPostVisitData({ ...postVisitData, diagnosis: e.target.value })
                }
                placeholder="Enter diagnosis"
                required
              />
            </div>

            <div className="form-group">
              <label>Clinical Notes *</label>
              <textarea
                value={postVisitData.clinical_notes}
                onChange={(e) =>
                  setPostVisitData({ ...postVisitData, clinical_notes: e.target.value })
                }
                placeholder="Enter clinical notes"
                required
              />
            </div>

            <h3>Prescriptions</h3>
            {postVisitData.prescriptions.map((prescription, index) => (
              <div key={index} className="symptom-item">
                <div className="form-group">
                  <label>Medication Name *</label>
                  <input
                    type="text"
                    value={prescription.medication_name}
                    onChange={(e) =>
                      updatePrescription(index, 'medication_name', e.target.value)
                    }
                    placeholder="e.g., Paracetamol"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Dosage *</label>
                  <input
                    type="text"
                    value={prescription.dosage}
                    onChange={(e) => updatePrescription(index, 'dosage', e.target.value)}
                    placeholder="e.g., 500mg"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Frequency *</label>
                  <input
                    type="text"
                    value={prescription.frequency}
                    onChange={(e) =>
                      updatePrescription(index, 'frequency', e.target.value)
                    }
                    placeholder="e.g., Twice daily, Every 8 hours"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Duration *</label>
                  <input
                    type="text"
                    value={prescription.duration}
                    onChange={(e) => updatePrescription(index, 'duration', e.target.value)}
                    placeholder="e.g., 7 days, 2 weeks"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Instructions</label>
                  <textarea
                    value={prescription.instructions}
                    onChange={(e) =>
                      updatePrescription(index, 'instructions', e.target.value)
                    }
                    placeholder="e.g., Take after meals"
                  />
                </div>

                {postVisitData.prescriptions.length > 1 && (
                  <button
                    onClick={() => removePrescription(index)}
                    className="btn btn-danger"
                  >
                    Remove Prescription
                  </button>
                )}
              </div>
            ))}

            <button onClick={addPrescription} className="btn btn-secondary">
              Add Another Prescription
            </button>

            <div style={{ marginTop: '1.5rem' }}>
              <button
                onClick={() => setShowPostVisitForm(false)}
                className="btn btn-secondary"
              >
                Cancel
              </button>
              <button
                onClick={submitPostVisitNotes}
                className="btn btn-success"
                style={{ marginLeft: '0.5rem' }}
              >
                Save Post-Visit Notes
              </button>
            </div>
          </div>
        )}

        {appointment.diagnosis && (
          <div className="card">
            <h2>Diagnosis & Treatment</h2>
            <p>
              <strong>Diagnosis:</strong> {appointment.diagnosis}
            </p>
            {appointment.clinical_notes && (
              <div style={{ marginTop: '1rem' }}>
                <strong>Clinical Notes:</strong>
                <p>{appointment.clinical_notes}</p>
              </div>
            )}
          </div>
        )}

        {appointment.prescriptions && appointment.prescriptions.length > 0 && (
          <div className="card">
            <h2>Prescriptions</h2>
            {appointment.prescriptions.map((prescription, index) => (
              <div key={index} style={{ marginBottom: '1rem', padding: '1rem', background: '#f8f9fa', borderRadius: '4px' }}>
                <h4>{prescription.medication_name}</h4>
                <p>
                  <strong>Dosage:</strong> {prescription.dosage}
                </p>
                <p>
                  <strong>Frequency:</strong> {prescription.frequency}
                </p>
                <p>
                  <strong>Duration:</strong> {prescription.duration}
                </p>
                {prescription.instructions && (
                  <p>
                    <strong>Instructions:</strong> {prescription.instructions}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}

        {appointment.post_visit_summary && (
          <div className="card">
            <h2>Patient-Friendly Summary</h2>
            <div style={{ whiteSpace: 'pre-wrap', lineHeight: '1.6' }}>
              {appointment.post_visit_summary}
            </div>
          </div>
        )}

        <button
          onClick={() => navigate(user.role === 'patient' ? '/patient' : '/doctor')}
          className="btn btn-secondary"
        >
          Back to Dashboard
        </button>
      </div>
    </div>
  );
}

export default AppointmentDetail;
