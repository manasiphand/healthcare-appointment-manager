from sqlalchemy import Column, Integer, ForeignKey, String, Text
from sqlalchemy.orm import relationship
from app.db.base import Base

class Prescription(Base):
    __tablename__ = "prescriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id", ondelete="CASCADE"), nullable=False)
    medication_name = Column(String, nullable=False)
    dosage = Column(String, nullable=False)  # e.g., "500mg"
    frequency = Column(String, nullable=False)  # e.g., "twice daily", "every 8 hours"
    duration = Column(String, nullable=False)  # e.g., "7 days", "2 weeks"
    instructions = Column(Text, nullable=True)  # e.g., "Take after meals"
    
    # Relationships
    appointment = relationship("Appointment", back_populates="prescriptions")
