from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
from app.db.session import SessionLocal
from app.models.appointment import Appointment, AppointmentStatus
from app.models.prescription import Prescription
from app.models.notification import Notification, NotificationType, NotificationStatus
from app.services.email_service import EmailService
from app.core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def send_appointment_reminders():
    """Send reminders for appointments in the next 24 hours"""
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        reminder_time = now + timedelta(hours=settings.REMINDER_HOURS_BEFORE)
        
        # Find appointments in the next 24 hours
        upcoming_appointments = db.query(Appointment).filter(
            Appointment.status == AppointmentStatus.CONFIRMED,
            Appointment.appointment_datetime >= now,
            Appointment.appointment_datetime <= reminder_time
        ).all()
        
        for appointment in upcoming_appointments:
            # Check if reminder already sent
            existing_reminder = db.query(Notification).filter(
                Notification.user_id == appointment.patient_id,
                Notification.notification_type == NotificationType.APPOINTMENT_REMINDER,
                Notification.status == NotificationStatus.SENT
            ).first()
            
            if not existing_reminder:
                # Send reminder to patient
                success = EmailService.send_appointment_reminder(
                    email=appointment.patient.email,
                    name=appointment.patient.full_name,
                    doctor_name=appointment.doctor.user.full_name,
                    appointment_datetime=appointment.appointment_datetime
                )
                
                # Log notification
                notification = Notification(
                    user_id=appointment.patient_id,
                    notification_type=NotificationType.APPOINTMENT_REMINDER,
                    status=NotificationStatus.SENT if success else NotificationStatus.FAILED,
                    subject="Appointment Reminder",
                    message=f"Reminder for appointment with Dr. {appointment.doctor.user.full_name}",
                    email_sent=success
                )
                db.add(notification)
        
        db.commit()
        logger.info(f"Processed {len(upcoming_appointments)} appointment reminders")
        
    except Exception as e:
        logger.error(f"Error sending appointment reminders: {str(e)}")
        db.rollback()
    finally:
        db.close()

def send_medication_reminders():
    """Send daily medication reminders"""
    db = SessionLocal()
    try:
        # Find all active prescriptions from completed appointments
        from datetime import date
        today = date.today()
        
        completed_appointments = db.query(Appointment).filter(
            Appointment.status == AppointmentStatus.COMPLETED
        ).all()
        
        for appointment in completed_appointments:
            if appointment.prescriptions:
                patient = appointment.patient
                
                for prescription in appointment.prescriptions:
                    # Send reminder (simplified - in production, parse duration and frequency)
                    success = EmailService.send_medication_reminder(
                        email=patient.email,
                        name=patient.full_name,
                        medication_name=prescription.medication_name,
                        dosage=prescription.dosage,
                        time_of_day=prescription.frequency
                    )
                    
                    if success:
                        logger.info(f"Sent medication reminder to {patient.email}")
        
    except Exception as e:
        logger.error(f"Error sending medication reminders: {str(e)}")
    finally:
        db.close()

def retry_failed_notifications():
    """Retry sending failed email notifications"""
    db = SessionLocal()
    try:
        max_retries = 3
        failed_notifications = db.query(Notification).filter(
            Notification.status == NotificationStatus.FAILED,
            Notification.retry_count < max_retries
        ).limit(50).all()
        
        for notification in failed_notifications:
            user = notification.user
            success = EmailService.send_email(
                to_email=user.email,
                subject=notification.subject,
                content=notification.message
            )
            
            if success:
                notification.status = NotificationStatus.SENT
                notification.email_sent = True
                notification.sent_at = datetime.utcnow()
            else:
                notification.retry_count += 1
                notification.last_retry_at = datetime.utcnow()
        
        db.commit()
        logger.info(f"Retried {len(failed_notifications)} failed notifications")
        
    except Exception as e:
        logger.error(f"Error retrying notifications: {str(e)}")
        db.rollback()
    finally:
        db.close()

# Initialize scheduler
scheduler = BackgroundScheduler()

def start_background_jobs():
    """Start all background jobs"""
    # Send appointment reminders every hour
    scheduler.add_job(
        send_appointment_reminders,
        'interval',
        hours=1,
        id='appointment_reminders'
    )
    
    # Send medication reminders daily at 9 AM
    scheduler.add_job(
        send_medication_reminders,
        'cron',
        hour=9,
        minute=0,
        id='medication_reminders'
    )
    
    # Retry failed notifications every 30 minutes
    scheduler.add_job(
        retry_failed_notifications,
        'interval',
        minutes=30,
        id='retry_notifications'
    )
    
    scheduler.start()
    logger.info("Background jobs started")

def stop_background_jobs():
    """Stop all background jobs"""
    scheduler.shutdown()
    logger.info("Background jobs stopped")
