from sqlalchemy import Column, Integer, ForeignKey, String, Text
from sqlalchemy.orm import relationship
from app.db.base import Base

class Symptom(Base):
    __tablename__ = "symptoms"
    
    id = Column(Integer, primary_key=True, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id", ondelete="CASCADE"), nullable=False)
    symptom_name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    duration = Column(String, nullable=True)  # e.g., "3 days", "1 week"
    severity = Column(String, nullable=True)  # e.g., "mild", "moderate", "severe"
    
    # Relationships
    appointment = relationship("Appointment", back_populates="symptoms")
