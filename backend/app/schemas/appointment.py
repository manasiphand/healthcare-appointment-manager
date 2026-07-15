from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.appointment import AppointmentStatus, UrgencyLevel

class SymptomBase(BaseModel):
    symptom_name: str
    description: Optional[str] = None
    duration: Optional[str] = None
    severity: Optional[str] = None

class SymptomCreate(SymptomBase):
    pass

class SymptomResponse(SymptomBase):
    id: int
    appointment_id: int
    
    class Config:
        from_attributes = True

class PrescriptionBase(BaseModel):
    medication_name: str
    dosage: str
    frequency: str
    duration: str
    instructions: Optional[str] = None

class PrescriptionCreate(PrescriptionBase):
    pass

class PrescriptionResponse(PrescriptionBase):
    id: int
    appointment_id: int
    
    class Config:
        from_attributes = True

class AppointmentCreate(BaseModel):
    doctor_id: int
    appointment_datetime: datetime
    symptoms: List[SymptomCreate] = []

class AppointmentUpdate(BaseModel):
    status: Optional[AppointmentStatus] = None
    appointment_datetime: Optional[datetime] = None

class PostVisitNotesCreate(BaseModel):
    diagnosis: str
    clinical_notes: str
    prescriptions: List[PrescriptionCreate] = []

class AppointmentResponse(BaseModel):
    id: int
    patient_id: int
    patient_name: str
    patient_email: str
    patient_phone: Optional[str]
    doctor_id: int
    doctor_name: str
    doctor_specialization: str
    appointment_datetime: datetime
    status: AppointmentStatus
    chief_complaint: Optional[str] = None
    urgency_level: Optional[UrgencyLevel] = None
    pre_visit_summary: Optional[str] = None
    suggested_questions: Optional[str] = None
    diagnosis: Optional[str] = None
    clinical_notes: Optional[str] = None
    post_visit_summary: Optional[str] = None
    symptoms: List[SymptomResponse] = []
    prescriptions: List[PrescriptionResponse] = []
    created_at: datetime
    
    class Config:
        from_attributes = True

class AvailableSlot(BaseModel):
    start_time: datetime
    end_time: datetime
    is_available: bool
