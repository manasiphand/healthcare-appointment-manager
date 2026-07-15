from sqlalchemy import Column, Integer, ForeignKey, DateTime, String, Enum as SQLEnum, Text, Index
from sqlalchemy.orm import relationship
from app.db.base import Base
import enum

class AppointmentStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"

class UrgencyLevel(str, enum.Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

class Appointment(Base):
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    appointment_datetime = Column(DateTime(timezone=True), nullable=False, index=True)
    status = Column(SQLEnum(AppointmentStatus), default=AppointmentStatus.PENDING, nullable=False)
    
    # Pre-visit information
    chief_complaint = Column(String, nullable=True)
    urgency_level = Column(SQLEnum(UrgencyLevel), nullable=True)
    pre_visit_summary = Column(Text, nullable=True)  # AI-generated summary
    suggested_questions = Column(Text, nullable=True)  # AI-generated questions (JSON array as text)
    
    # Post-visit information
    diagnosis = Column(Text, nullable=True)
    clinical_notes = Column(Text, nullable=True)
    post_visit_summary = Column(Text, nullable=True)  # AI-generated patient-friendly summary
    
    # Calendar integration
    patient_calendar_event_id = Column(String, nullable=True)
    doctor_calendar_event_id = Column(String, nullable=True)
    
    # Slot hold mechanism
    held_until = Column(DateTime(timezone=True), nullable=True)  # Temporary hold during booking
    
    created_at = Column(DateTime(timezone=True), server_default="now()")
    updated_at = Column(DateTime(timezone=True), onupdate="now()")
    
    # Relationships
    patient = relationship("User", back_populates="appointments", foreign_keys=[patient_id])
    doctor = relationship("Doctor", back_populates="appointments")
    symptoms = relationship("Symptom", back_populates="appointment", cascade="all, delete-orphan")
    prescriptions = relationship("Prescription", back_populates="appointment", cascade="all, delete-orphan")
    
    # Index for preventing double-booking
    __table_args__ = (
        Index('idx_doctor_datetime', 'doctor_id', 'appointment_datetime'),
    )
