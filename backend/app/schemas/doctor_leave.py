from pydantic import BaseModel
from datetime import date
from typing import Optional

class DoctorLeaveCreate(BaseModel):
    doctor_id: int
    leave_date: date
    reason: Optional[str] = None

class DoctorLeaveResponse(BaseModel):
    id: int
    doctor_id: int
    leave_date: date
    reason: Optional[str] = None
    
    class Config:
        from_attributes = True
