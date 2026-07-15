import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { doctorAPI, appointmentAPI } from '../services/api';
import { format } from 'date-fns';

function BookAppointment({ user, onLogout }) {
  const [step, setStep] = useState(1);
  const [specialization, setSpecialization] = useState('');
  const [doctors, setDoctors] = useState([]);
  const [selectedDoctor, setSelectedDoctor] = useState(null);
  const [selectedDate, setSelectedDate] = useState('');
  const [availableSlots, setAvailableSlots] = useState([]);
  const [selectedSlot, setSelectedSlot] = useState(null);
  const [symptoms, setSymptoms] = useState([
    { symptom_name: '', description: '', duration: '', severity: 'moderate' },
  ]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const searchDoctors = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await doctorAPI.search(specialization);
      setDoctors(response.data);
      if (response.data.length === 0) {
        setError('No doctors found for this specialization');
      }
    } catch (err) {
      setError('Failed to search doctors');
    } finally {
      setLoading(false);
    }
  };

  const selectDoctor = (doctor) => {
    setSelectedDoctor(doctor);
    setStep(2);
  };

  const fetchAvailableSlots = async () => {
    if (!selectedDate) return;
    setLoading(true);
    try {
      const response = await appointmentAPI.getAvailableSlots(
        selectedDoctor.id,
        selectedDate
      );
      setAvailableSlots(response.data.available_slots || []);
    } catch (err) {
      setError('Failed to load available slots');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedDate && selectedDoctor) {
      fetchAvailableSlots();
    }
  }, [selectedDate]);

  const addSymptom = () => {
    setSymptoms([
      ...symptoms,
      { symptom_name: '', description: '', duration: '', severity: 'moderate' },
    ]);
  };

  const removeSymptom = (index) => {
    setSymptoms(symptoms.filter((_, i) => i !== index));
  };

  const updateSymptom = (index, field, value) => {
    const updatedSymptoms = symptoms.map((symptom, i) =>
      i === index ? { ...symptom, [field]: value } : symptom
    );
    setSymptoms(updatedSymptoms);
  };

  const bookAppointment = async () => {
    setLoading(true);
    setError('');
    try {
      const appointmentData = {
        doctor_id: selectedDoctor.id,
        appointment_datetime: selectedSlot.start_time,
        symptoms: symptoms.filter((s) => s.symptom_name.trim() !== ''),
      };

      const response = await appointmentAPI.create(appointmentData);
      navigate('/patient');
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Failed to book appointment. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <nav>
        <h1>Book Appointment</h1>
        <button onClick={onLogout}>Logout</button>
      </nav>

      <div className="container">
        {/* Step 1: Search and Select Doctor */}
        {step === 1 && (
          <div className="card">
            <h2>Step 1: Find a Doctor</h2>
            <div className="form-group">
              <label>Search by Specialization</label>
              <input
                type="text"
                value={specialization}
                onChange={(e) => setSpecialization(e.target.value)}
                placeholder="e.g., Cardiology, Dermatology, General"
              />
            </div>
            <button onClick={searchDoctors} className="btn btn-primary" disabled={loading}>
              {loading ? 'Searching...' : 'Search Doctors'}
            </button>

            {error && <div className="error-message">{error}</div>}

            <div className="doctor-grid">
              {doctors.map((doctor) => (
                <div key={doctor.id} className="doctor-card">
                  <h3>Dr. {doctor.full_name}</h3>
                  <p className="specialization">{doctor.specialization}</p>
                  {doctor.qualification && <p>{doctor.qualification}</p>}
                  {doctor.experience_years && (
                    <p>{doctor.experience_years} years of experience</p>
                  )}
                  {doctor.consultation_fee && (
                    <p>
                      <strong>Fee:</strong> ₹{doctor.consultation_fee}
                    </p>
                  )}
                  {doctor.bio && <p style={{ fontSize: '0.9rem', color: '#666' }}>{doctor.bio}</p>}
                  <button
                    onClick={() => selectDoctor(doctor)}
                    className="btn btn-primary"
                    style={{ marginTop: '0.5rem', width: '100%' }}
                  >
                    Select Doctor
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Step 2: Select Date and Time */}
        {step === 2 && (
          <div className="card">
            <h2>Step 2: Select Date and Time</h2>
            <p>
              <strong>Selected Doctor:</strong> Dr. {selectedDoctor.full_name} (
              {selectedDoctor.specialization})
            </p>

            <div className="form-group">
              <label>Select Date</label>
              <input
                type="date"
                value={selectedDate}
                onChange={(e) => setSelectedDate(e.target.value)}
                min={new Date().toISOString().split('T')[0]}
              />
            </div>

            {selectedDate && availableSlots.length > 0 && (
              <div>
                <h3>Available Time Slots</h3>
                <div className="time-slots-grid">
                  {availableSlots.map((slot, index) => (
                    <div
                      key={index}
                      className={`time-slot ${
                        slot.is_available
                          ? selectedSlot?.start_time === slot.start_time
                            ? 'selected'
                            : 'available'
                          : 'unavailable'
                      }`}
                      onClick={() => slot.is_available && setSelectedSlot(slot)}
                    >
                      {format(new Date(slot.start_time), 'h:mm a')}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {selectedDate && availableSlots.length === 0 && !loading && (
              <p>No available slots for this date. Please select another date.</p>
            )}

            <div style={{ marginTop: '1rem' }}>
              <button onClick={() => setStep(1)} className="btn btn-secondary">
                Back
              </button>
              <button
                onClick={() => setStep(3)}
                className="btn btn-primary"
                style={{ marginLeft: '0.5rem' }}
                disabled={!selectedSlot}
              >
                Continue to Symptoms
              </button>
            </div>
          </div>
        )}

        {/* Step 3: Enter Symptoms */}
        {step === 3 && (
          <div className="card">
            <h2>Step 3: Describe Your Symptoms</h2>
            <p>Help us prepare for your visit by describing your symptoms.</p>

            <div className="symptoms-list">
              {symptoms.map((symptom, index) => (
                <div key={index} className="symptom-item">
                  <div className="form-group">
                    <label>Symptom Name *</label>
                    <input
                      type="text"
                      value={symptom.symptom_name}
                      onChange={(e) =>
                        updateSymptom(index, 'symptom_name', e.target.value)
                      }
                      placeholder="e.g., Headache, Fever, Cough"
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label>Description</label>
                    <textarea
                      value={symptom.description}
                      onChange={(e) =>
                        updateSymptom(index, 'description', e.target.value)
                      }
                      placeholder="Describe your symptom in detail"
                    />
                  </div>

                  <div className="form-group">
                    <label>Duration</label>
                    <input
                      type="text"
                      value={symptom.duration}
                      onChange={(e) => updateSymptom(index, 'duration', e.target.value)}
                      placeholder="e.g., 3 days, 1 week"
                    />
                  </div>

                  <div className="form-group">
                    <label>Severity</label>
                    <select
                      value={symptom.severity}
                      onChange={(e) => updateSymptom(index, 'severity', e.target.value)}
                    >
                      <option value="mild">Mild</option>
                      <option value="moderate">Moderate</option>
                      <option value="severe">Severe</option>
                    </select>
                  </div>

                  {symptoms.length > 1 && (
                    <button
                      onClick={() => removeSymptom(index)}
                      className="btn btn-danger"
                    >
                      Remove Symptom
                    </button>
                  )}
                </div>
              ))}
            </div>

            <button onClick={addSymptom} className="btn btn-secondary">
              Add Another Symptom
            </button>

            {error && <div className="error-message">{error}</div>}

            <div style={{ marginTop: '1.5rem' }}>
              <button onClick={() => setStep(2)} className="btn btn-secondary">
                Back
              </button>
              <button
                onClick={bookAppointment}
                className="btn btn-success"
                style={{ marginLeft: '0.5rem' }}
                disabled={loading || symptoms.every((s) => !s.symptom_name.trim())}
              >
                {loading ? 'Booking...' : 'Confirm Appointment'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default BookAppointment;
