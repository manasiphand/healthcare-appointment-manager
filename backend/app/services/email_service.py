from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
from typing import Optional
from app.core.config import settings
from datetime import datetime

class EmailService:
    @staticmethod
    def send_email(
        to_email: str,
        subject: str,
        content: str,
        content_type: str = "text/html"
    ) -> bool:
        """Send email using SendGrid"""
        if not settings.SENDGRID_API_KEY:
            print(f"Email would be sent to {to_email}: {subject}")
            return True  # Simulate success when no API key
        
        try:
            message = Mail(
                from_email=Email(settings.FROM_EMAIL),
                to_emails=To(to_email),
                subject=subject,
                html_content=Content(content_type, content)
            )
            
            sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
            response = sg.send(message)
            
            return response.status_code in [200, 201, 202]
            
        except Exception as e:
            print(f"Email send error: {str(e)}")
            return False
    
    @staticmethod
    def send_booking_confirmation(
        patient_email: str,
        patient_name: str,
        doctor_name: str,
        appointment_datetime: datetime,
        doctor_specialization: str
    ) -> bool:
        """Send booking confirmation email to patient"""
        subject = "Appointment Confirmation - Healthcare Manager"
        content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <h2 style="color: #2c3e50;">Appointment Confirmed</h2>
                <p>Dear {patient_name},</p>
                <p>Your appointment has been successfully booked.</p>
                <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p><strong>Doctor:</strong> Dr. {doctor_name}</p>
                    <p><strong>Specialization:</strong> {doctor_specialization}</p>
                    <p><strong>Date & Time:</strong> {appointment_datetime.strftime('%B %d, %Y at %I:%M %p')}</p>
                </div>
                <p>Please arrive 10 minutes early for your appointment.</p>
                <p>If you need to cancel or reschedule, please contact us at least 24 hours in advance.</p>
                <p>Best regards,<br>Healthcare Management Team</p>
            </body>
        </html>
        """
        return EmailService.send_email(patient_email, subject, content)
    
    @staticmethod
    def send_doctor_notification(
        doctor_email: str,
        doctor_name: str,
        patient_name: str,
        appointment_datetime: datetime
    ) -> bool:
        """Send notification to doctor about new appointment"""
        subject = "New Appointment Scheduled"
        content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <h2 style="color: #2c3e50;">New Appointment</h2>
                <p>Dear Dr. {doctor_name},</p>
                <p>A new appointment has been scheduled with you.</p>
                <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p><strong>Patient:</strong> {patient_name}</p>
                    <p><strong>Date & Time:</strong> {appointment_datetime.strftime('%B %d, %Y at %I:%M %p')}</p>
                </div>
                <p>Please review the patient's pre-visit symptom summary in your dashboard.</p>
                <p>Best regards,<br>Healthcare Management System</p>
            </body>
        </html>
        """
        return EmailService.send_email(doctor_email, subject, content)
    
    @staticmethod
    def send_appointment_reminder(
        email: str,
        name: str,
        doctor_name: str,
        appointment_datetime: datetime
    ) -> bool:
        """Send appointment reminder"""
        subject = "Appointment Reminder - Tomorrow"
        content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <h2 style="color: #2c3e50;">Appointment Reminder</h2>
                <p>Dear {name},</p>
                <p>This is a reminder about your upcoming appointment.</p>
                <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #ffc107;">
                    <p><strong>Doctor:</strong> Dr. {doctor_name}</p>
                    <p><strong>Date & Time:</strong> {appointment_datetime.strftime('%B %d, %Y at %I:%M %p')}</p>
                </div>
                <p>Please arrive 10 minutes early.</p>
                <p>Best regards,<br>Healthcare Management Team</p>
            </body>
        </html>
        """
        return EmailService.send_email(email, subject, content)
    
    @staticmethod
    def send_cancellation_notice(
        email: str,
        name: str,
        doctor_name: str,
        appointment_datetime: datetime,
        reason: Optional[str] = None
    ) -> bool:
        """Send appointment cancellation notice"""
        subject = "Appointment Cancelled"
        reason_text = f"<p><strong>Reason:</strong> {reason}</p>" if reason else ""
        content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <h2 style="color: #dc3545;">Appointment Cancelled</h2>
                <p>Dear {name},</p>
                <p>Your appointment has been cancelled.</p>
                <div style="background-color: #f8d7da; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #dc3545;">
                    <p><strong>Doctor:</strong> Dr. {doctor_name}</p>
                    <p><strong>Date & Time:</strong> {appointment_datetime.strftime('%B %d, %Y at %I:%M %p')}</p>
                    {reason_text}
                </div>
                <p>If you wish to reschedule, please book a new appointment through our portal.</p>
                <p>Best regards,<br>Healthcare Management Team</p>
            </body>
        </html>
        """
        return EmailService.send_email(email, subject, content)
    
    @staticmethod
    def send_medication_reminder(
        email: str,
        name: str,
        medication_name: str,
        dosage: str,
        time_of_day: str
    ) -> bool:
        """Send medication reminder"""
        subject = f"Medication Reminder: {medication_name}"
        content = f"""
        <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <h2 style="color: #17a2b8;">Medication Reminder</h2>
                <p>Dear {name},</p>
                <p>This is a reminder to take your medication.</p>
                <div style="background-color: #d1ecf1; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #17a2b8;">
                    <p><strong>Medication:</strong> {medication_name}</p>
                    <p><strong>Dosage:</strong> {dosage}</p>
                    <p><strong>Time:</strong> {time_of_day}</p>
                </div>
                <p>Please take your medication as prescribed by your doctor.</p>
                <p>Stay healthy!<br>Healthcare Management Team</p>
            </body>
        </html>
        """
        return EmailService.send_email(email, subject, content)
