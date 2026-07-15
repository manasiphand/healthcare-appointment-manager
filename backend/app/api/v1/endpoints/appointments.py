from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime, timedelta, date as date_type
from app.db.session import get_db
from app.core.security import get_current_user, require_role
from app.core.config import settings
from app.schemas.appointment import (
    AppointmentCreate, AppointmentUpdate, AppointmentResponse,
    PostVisitNotesCreate, AvailableSlot, SymptomResponse, PrescriptionResponse
)
from app.models.user import User, UserRole
from app.models.doctor import Doctor
from app.models.appointment import Appointment, AppointmentStatus
from app.models.symptom import Symptom
from app.models.prescription import Prescription
from app.models.doctor_leave import DoctorLeave
from app.services.llm_service import LLMService
from app.services.email_service import EmailService
from app.services.calendar_service import GoogleCalendarService
import json

router = APIRouter()

def get_appointment_response(appointment: Appointment) -> AppointmentResponse:
    """Helper to convert Appointment model to response schema"""
    return AppointmentResponse(
        id=appointment.id,
        patient_id=appointment.patient_id,
        patient_name=appointment.patient.full_name,
        patient_email=appointment.patient.email,
        patient_phone=appointment.patient.phone,
        doctor_id=appointment.doctor_id,
        doctor_name=appointment.doctor.user.full_name,
        doctor_specialization=appointment.doctor.specialization,
        appointment_datetime=appointment.appointment_datetime,
        status=appointment.status,
        chief_complaint=appointment.chief_complaint,
        urgency_level=appointment.urgency_level,
        pre_visit_summary=appointment.pre_visit_summary,
        suggested_questions=appointment.suggested_questions,
        diagnosis=appointment.diagnosis,
        clinical_notes=appointment.clinical_notes,
        post_visit_summary=appointment.post_visit_summary,
        symptoms=[SymptomResponse.from_orm(s) for s in appointment.symptoms],
        prescriptions=[PrescriptionResponse.from_orm(p) for p in appointment.prescriptions],
        created_at=appointment.created_at
    )

@router.post("/", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(
    appointment_data: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["patient"]))
):
    """Patient books an appointment with slot hold mechanism for double-booking prevention"""
    
    # Verify doctor exists
    doctor = db.query(Doctor).filter(Doctor.id == appointment_data.doctor_id).first()
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    # Check if doctor is on leave
    appointment_date = appointment_data.appointment_datetime.date()
    doctor_leave = db.query(DoctorLeave).filter(
        DoctorLeave.doctor_id == appointment_data.doctor_id,
        DoctorLeave.leave_date == appointment_date
    ).first()
    
    if doctor_leave:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Doctor is on leave on this date"
        )
    
    # **CRITICAL: Pessimistic locking to prevent double-booking**
    # Lock the row for this time slot using SELECT FOR UPDATE
    now = datetime.utcnow()
    
    # Check for existing appointments at this exact time (including held slots)
    conflicting_appointment = db.query(Appointment).filter(
        Appointment.doctor_id == appointment_data.doctor_id,
        Appointment.appointment_datetime == appointment_data.appointment_datetime,
        or_(
            Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED]),
            and_(
                Appointment.held_until.isnot(None),
                Appointment.held_until > now
            )
        )
    ).with_for_update().first()
    
    if conflicting_appointment:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This slot is already booked or being held by another user"
        )
    
    # Create appointment with temporary hold
    hold_duration = timedelta(minutes=settings.SLOT_HOLD_DURATION_MINUTES)
    new_appointment = Appointment(
        patient_id=current_user.id,
        doctor_id=appointment_data.doctor_id,
        appointment_datetime=appointment_data.appointment_datetime,
        status=AppointmentStatus.PENDING,
        held_until=now + hold_duration
    )
    
    db.add(new_appointment)
    db.flush()  # Get the ID without committing
    
    # Add symptoms
    for symptom_data in appointment_data.symptoms:
        symptom = Symptom(
            appointment_id=new_appointment.id,
            symptom_name=symptom_data.symptom_name,
            description=symptom_data.description,
            duration=symptom_data.duration,
            severity=symptom_data.severity
        )
        db.add(symptom)
    
    db.flush()
    
    # Generate AI pre-visit summary
    try:
        llm_result = LLMService.generate_pre_visit_summary(appointment_data.symptoms)
        new_appointment.urgency_level = llm_result["urgency_level"]
        new_appointment.chief_complaint = llm_result["chief_complaint"]
        new_appointment.suggested_questions = llm_result["suggested_questions"]
        new_appointment.pre_visit_summary = f"Urgency: {llm_result['urgency_level']}\nChief Complaint: {llm_result['chief_complaint']}"
    except Exception as e:
        print(f"LLM service error: {str(e)}")
        # Continue without AI summary - graceful degradation
    
    # Confirm the appointment
    new_appointment.status = AppointmentStatus.CONFIRMED
    new_appointment.held_until = None  # Release the hold
    
    db.commit()
    db.refresh(new_appointment)
    
    # Send email notifications
    try:
        EmailService.send_booking_confirmation(
            patient_email=current_user.email,
            patient_name=current_user.full_name,
            doctor_name=doctor.user.full_name,
            appointment_datetime=appointment_data.appointment_datetime,
            doctor_specialization=doctor.specialization
        )
        
        EmailService.send_doctor_notification(
            doctor_email=doctor.user.email,
            doctor_name=doctor.user.full_name,
            patient_name=current_user.full_name,
            appointment_datetime=appointment_data.appointment_datetime
        )
    except Exception as e:
        print(f"Email notification error: {str(e)}")
    
    # Create Google Calendar events
    try:
        if current_user.google_calendar_token or doctor.user.google_calendar_token:
            calendar_events = GoogleCalendarService.create_appointment_events(
                patient_access_token=current_user.google_calendar_token,
                patient_refresh_token=current_user.google_calendar_refresh_token,
                doctor_access_token=doctor.user.google_calendar_token,
                doctor_refresh_token=doctor.user.google_calendar_refresh_token,
                patient_name=current_user.full_name,
                doctor_name=doctor.user.full_name,
                appointment_datetime=appointment_data.appointment_datetime,
                duration_minutes=doctor.slot_duration_minutes
            )
            
            new_appointment.patient_calendar_event_id = calendar_events.get("patient_event_id")
            new_appointment.doctor_calendar_event_id = calendar_events.get("doctor_event_id")
            db.commit()
    except Exception as e:
        print(f"Calendar integration error: {str(e)}")
    
    return get_appointment_response(new_appointment)

@router.get("/my-appointments", response_model=List[AppointmentResponse])
def get_my_appointments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get appointments for current user (patient or doctor)"""
    
    if current_user.role == UserRole.PATIENT:
        appointments = db.query(Appointment).filter(
            Appointment.patient_id == current_user.id
        ).order_by(Appointment.appointment_datetime.desc()).all()
    
    elif current_user.role == UserRole.DOCTOR:
        doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if not doctor:
            return []
        appointments = db.query(Appointment).filter(
            Appointment.doctor_id == doctor.id
        ).order_by(Appointment.appointment_datetime.desc()).all()
    
    else:
        return []
    
    return [get_appointment_response(apt) for apt in appointments]

@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get appointment details"""
    
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    # Check authorization
    if current_user.role == UserRole.PATIENT and appointment.patient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this appointment"
        )
    
    if current_user.role == UserRole.DOCTOR:
        doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
        if not doctor or appointment.doctor_id != doctor.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view this appointment"
            )
    
    return get_appointment_response(appointment)

@router.post("/{appointment_id}/post-visit-notes", response_model=AppointmentResponse)
def add_post_visit_notes(
    appointment_id: int,
    notes_data: PostVisitNotesCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["doctor"]))
):
    """Doctor adds post-visit notes and prescription"""
    
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    # Verify this doctor owns the appointment
    doctor = db.query(Doctor).filter(Doctor.user_id == current_user.id).first()
    if not doctor or appointment.doctor_id != doctor.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this appointment"
        )
    
    # Update appointment with diagnosis and notes
    appointment.diagnosis = notes_data.diagnosis
    appointment.clinical_notes = notes_data.clinical_notes
    appointment.status = AppointmentStatus.COMPLETED
    
    # Add prescriptions
    for prescription_data in notes_data.prescriptions:
        prescription = Prescription(
            appointment_id=appointment.id,
            medication_name=prescription_data.medication_name,
            dosage=prescription_data.dosage,
            frequency=prescription_data.frequency,
            duration=prescription_data.duration,
            instructions=prescription_data.instructions
        )
        db.add(prescription)
    
    db.flush()
    
    # Generate AI post-visit summary
    try:
        prescription_list = [p.dict() for p in notes_data.prescriptions]
        post_visit_summary = LLMService.generate_post_visit_summary(
            diagnosis=notes_data.diagnosis,
            clinical_notes=notes_data.clinical_notes,
            prescriptions=prescription_list
        )
        appointment.post_visit_summary = post_visit_summary
    except Exception as e:
        print(f"LLM service error: {str(e)}")
    
    db.commit()
    db.refresh(appointment)
    
    return get_appointment_response(appointment)

@router.put("/{appointment_id}/cancel")
def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cancel an appointment"""
    
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    # Check authorization
    if current_user.role == UserRole.PATIENT and appointment.patient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to cancel this appointment"
        )
    
    appointment.status = AppointmentStatus.CANCELLED
    
    # Send notifications
    try:
        EmailService.send_cancellation_notice(
            email=appointment.patient.email,
            name=appointment.patient.full_name,
            doctor_name=appointment.doctor.user.full_name,
            appointment_datetime=appointment.appointment_datetime
        )
    except Exception as e:
        print(f"Email error: {str(e)}")
    
    # Delete calendar events
    try:
        if appointment.patient_calendar_event_id:
            GoogleCalendarService.delete_event(
                appointment.patient.google_calendar_token,
                appointment.patient.google_calendar_refresh_token,
                appointment.patient_calendar_event_id
            )
        
        if appointment.doctor_calendar_event_id:
            GoogleCalendarService.delete_event(
                appointment.doctor.user.google_calendar_token,
                appointment.doctor.user.google_calendar_refresh_token,
                appointment.doctor_calendar_event_id
            )
    except Exception as e:
        print(f"Calendar error: {str(e)}")
    
    db.commit()
    
    return {"message": "Appointment cancelled successfully"}

@router.get("/doctors/{doctor_id}/available-slots")
def get_available_slots(
    doctor_id: int,
    date: date_type = Query(...),
    db: Session = Depends(get_db)
):
    """Get available time slots for a doctor on a specific date"""
    
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    # Check if doctor is on leave
    doctor_leave = db.query(DoctorLeave).filter(
        DoctorLeave.doctor_id == doctor_id,
        DoctorLeave.leave_date == date
    ).first()
    
    if doctor_leave:
        return {"available_slots": [], "message": "Doctor is on leave on this date"}
    
    # Get doctor's schedule for this day
    day_name = date.strftime("%A").lower()
    schedule = db.query(DoctorSchedule).filter(
        DoctorSchedule.doctor_id == doctor_id,
        DoctorSchedule.day_of_week == day_name
    ).first()
    
    if not schedule:
        return {"available_slots": [], "message": "Doctor does not work on this day"}
    
    # Generate time slots
    from datetime import datetime, timedelta
    slots = []
    current_time = datetime.combine(date, schedule.start_time)
    end_time = datetime.combine(date, schedule.end_time)
    slot_duration = timedelta(minutes=doctor.slot_duration_minutes)
    
    while current_time + slot_duration <= end_time:
        # Check if slot is already booked
        existing_appointment = db.query(Appointment).filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_datetime == current_time,
            Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
        ).first()
        
        slots.append(AvailableSlot(
            start_time=current_time,
            end_time=current_time + slot_duration,
            is_available=existing_appointment is None
        ))
        
        current_time += slot_duration
    
    return {"available_slots": slots}
