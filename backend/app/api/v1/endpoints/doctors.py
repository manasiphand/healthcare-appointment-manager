from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from app.db.session import get_db
from app.core.security import get_current_user, require_role
from app.schemas.doctor import DoctorCreate, DoctorUpdate, DoctorResponse, DoctorSearchResponse, DoctorScheduleCreate
from app.schemas.doctor_leave import DoctorLeaveCreate, DoctorLeaveResponse
from app.models.user import User, UserRole
from app.models.doctor import Doctor
from app.models.doctor_schedule import DoctorSchedule
from app.models.doctor_leave import DoctorLeave
from app.models.appointment import Appointment, AppointmentStatus
from app.core.security import get_password_hash
from app.services.email_service import EmailService
from datetime import date

router = APIRouter()

@router.post("/", response_model=DoctorResponse, status_code=status.HTTP_201_CREATED)
def create_doctor(
    doctor_data: DoctorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    """Admin creates a new doctor profile"""
    
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == doctor_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user account for doctor
    new_user = User(
        email=doctor_data.email,
        hashed_password=get_password_hash(doctor_data.password),
        full_name=doctor_data.full_name,
        phone=doctor_data.phone,
        role=UserRole.DOCTOR,
        is_active=True
    )
    db.add(new_user)
    db.flush()
    
    # Create doctor profile
    new_doctor = Doctor(
        user_id=new_user.id,
        specialization=doctor_data.specialization,
        qualification=doctor_data.qualification,
        experience_years=doctor_data.experience_years,
        consultation_fee=doctor_data.consultation_fee,
        bio=doctor_data.bio,
        slot_duration_minutes=doctor_data.slot_duration_minutes
    )
    db.add(new_doctor)
    db.flush()
    
    # Add schedules
    for schedule_data in doctor_data.schedules:
        schedule = DoctorSchedule(
            doctor_id=new_doctor.id,
            day_of_week=schedule_data.day_of_week,
            start_time=schedule_data.start_time,
            end_time=schedule_data.end_time
        )
        db.add(schedule)
    
    db.commit()
    db.refresh(new_doctor)
    
    # Prepare response
    response = DoctorResponse(
        id=new_doctor.id,
        user_id=new_doctor.user_id,
        full_name=new_user.full_name,
        email=new_user.email,
        phone=new_user.phone,
        specialization=new_doctor.specialization,
        qualification=new_doctor.qualification,
        experience_years=new_doctor.experience_years,
        consultation_fee=new_doctor.consultation_fee,
        bio=new_doctor.bio,
        slot_duration_minutes=new_doctor.slot_duration_minutes,
        schedules=[s for s in new_doctor.schedules]
    )
    
    return response

@router.get("/search", response_model=List[DoctorSearchResponse])
def search_doctors(
    specialization: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Search doctors by specialization"""
    
    query = db.query(Doctor).join(User)
    
    if specialization:
        query = query.filter(Doctor.specialization.ilike(f"%{specialization}%"))
    
    doctors = query.filter(User.is_active == True).all()
    
    result = []
    for doctor in doctors:
        result.append(DoctorSearchResponse(
            id=doctor.id,
            full_name=doctor.user.full_name,
            specialization=doctor.specialization,
            qualification=doctor.qualification,
            experience_years=doctor.experience_years,
            consultation_fee=doctor.consultation_fee,
            bio=doctor.bio,
            slot_duration_minutes=doctor.slot_duration_minutes
        ))
    
    return result

@router.get("/{doctor_id}", response_model=DoctorResponse)
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    """Get doctor details by ID"""
    
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    return DoctorResponse(
        id=doctor.id,
        user_id=doctor.user_id,
        full_name=doctor.user.full_name,
        email=doctor.user.email,
        phone=doctor.user.phone,
        specialization=doctor.specialization,
        qualification=doctor.qualification,
        experience_years=doctor.experience_years,
        consultation_fee=doctor.consultation_fee,
        bio=doctor.bio,
        slot_duration_minutes=doctor.slot_duration_minutes,
        schedules=[s for s in doctor.schedules]
    )

@router.put("/{doctor_id}", response_model=DoctorResponse)
def update_doctor(
    doctor_id: int,
    doctor_data: DoctorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    """Admin updates doctor profile"""
    
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    # Update fields
    update_data = doctor_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(doctor, field, value)
    
    db.commit()
    db.refresh(doctor)
    
    return DoctorResponse(
        id=doctor.id,
        user_id=doctor.user_id,
        full_name=doctor.user.full_name,
        email=doctor.user.email,
        phone=doctor.user.phone,
        specialization=doctor.specialization,
        qualification=doctor.qualification,
        experience_years=doctor.experience_years,
        consultation_fee=doctor.consultation_fee,
        bio=doctor.bio,
        slot_duration_minutes=doctor.slot_duration_minutes,
        schedules=[s for s in doctor.schedules]
    )

@router.post("/{doctor_id}/leaves", response_model=DoctorLeaveResponse, status_code=status.HTTP_201_CREATED)
def add_doctor_leave(
    doctor_id: int,
    leave_data: DoctorLeaveCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "doctor"]))
):
    """Add leave day for doctor and notify affected patients"""
    
    # Verify doctor exists
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    # Check if leave already exists for this date
    existing_leave = db.query(DoctorLeave).filter(
        DoctorLeave.doctor_id == doctor_id,
        DoctorLeave.leave_date == leave_data.leave_date
    ).first()
    
    if existing_leave:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Leave already exists for this date"
        )
    
    # Create leave
    new_leave = DoctorLeave(
        doctor_id=doctor_id,
        leave_date=leave_data.leave_date,
        reason=leave_data.reason
    )
    db.add(new_leave)
    
    # Find all appointments on this date that are not cancelled
    from datetime import datetime, timedelta
    start_of_day = datetime.combine(leave_data.leave_date, datetime.min.time())
    end_of_day = start_of_day + timedelta(days=1)
    
    affected_appointments = db.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.appointment_datetime >= start_of_day,
        Appointment.appointment_datetime < end_of_day,
        Appointment.status.in_([AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED])
    ).all()
    
    # Notify affected patients
    for appointment in affected_appointments:
        patient = appointment.patient
        EmailService.send_cancellation_notice(
            email=patient.email,
            name=patient.full_name,
            doctor_name=doctor.user.full_name,
            appointment_datetime=appointment.appointment_datetime,
            reason=f"Doctor is on leave: {leave_data.reason or 'Personal reasons'}"
        )
        # Cancel the appointment
        appointment.status = AppointmentStatus.CANCELLED
    
    db.commit()
    db.refresh(new_leave)
    
    return DoctorLeaveResponse.from_orm(new_leave)

@router.get("/{doctor_id}/leaves", response_model=List[DoctorLeaveResponse])
def get_doctor_leaves(doctor_id: int, db: Session = Depends(get_db)):
    """Get all leave days for a doctor"""
    
    leaves = db.query(DoctorLeave).filter(
        DoctorLeave.doctor_id == doctor_id
    ).all()
    
    return [DoctorLeaveResponse.from_orm(leave) for leave in leaves]
