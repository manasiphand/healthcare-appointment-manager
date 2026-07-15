from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# Import all models here to make them available for Alembic
from app.models.user import User
from app.models.doctor import Doctor
from app.models.appointment import Appointment
from app.models.symptom import Symptom
from app.models.prescription import Prescription
from app.models.notification import Notification
from app.models.doctor_leave import DoctorLeave
from app.models.doctor_schedule import DoctorSchedule
