from pydantic import BaseModel
from typing import Optional, List
from datetime import time
from app.models.doctor_schedule import DayOfWeek

class DoctorScheduleBase(BaseModel):
    day_of_week: DayOfWeek
    start_time: time
    end_time: time

class DoctorScheduleCreate(DoctorScheduleBase):
    pass

class DoctorScheduleResponse(DoctorScheduleBase):
    id: int
    doctor_id: int
    
    class Config:
        from_attributes = True

class DoctorBase(BaseModel):
    specialization: str
    qualification: Optional[str] = None
    experience_years: Optional[int] = None
    consultation_fee: Optional[int] = None
    bio: Optional[str] = None
    slot_duration_minutes: int = 30

class DoctorCreate(DoctorBase):
    email: str
    full_name: str
    password: str
    phone: Optional[str] = None
    schedules: List[DoctorScheduleCreate] = []

class DoctorUpdate(BaseModel):
    specialization: Optional[str] = None
    qualification: Optional[str] = None
    experience_years: Optional[int] = None
    consultation_fee: Optional[int] = None
    bio: Optional[str] = None
    slot_duration_minutes: Optional[int] = None

class DoctorResponse(DoctorBase):
    id: int
    user_id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    schedules: List[DoctorScheduleResponse] = []
    
    class Config:
        from_attributes = True

class DoctorSearchResponse(BaseModel):
    id: int
    full_name: str
    specialization: str
    qualification: Optional[str] = None
    experience_years: Optional[int] = None
    consultation_fee: Optional[int] = None
    bio: Optional[str] = None
    slot_duration_minutes: int
    
    class Config:
        from_attributes = True
