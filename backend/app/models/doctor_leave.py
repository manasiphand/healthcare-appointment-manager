from sqlalchemy import Column, Integer, Date, ForeignKey, String
from sqlalchemy.orm import relationship
from app.db.base import Base

class DoctorLeave(Base):
    __tablename__ = "doctor_leaves"
    
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    leave_date = Column(Date, nullable=False, index=True)
    reason = Column(String, nullable=True)
    
    # Relationships
    doctor = relationship("Doctor", back_populates="leaves")
