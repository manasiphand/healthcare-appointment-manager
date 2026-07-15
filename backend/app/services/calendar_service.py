from typing import Optional, Dict
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from app.core.config import settings
import json

class GoogleCalendarService:
    @staticmethod
    def get_calendar_service(access_token: str, refresh_token: Optional[str] = None):
        """Create Google Calendar API service"""
        if not access_token:
            return None
        
        try:
            creds = Credentials(
                token=access_token,
                refresh_token=refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=settings.GOOGLE_CLIENT_ID,
                client_secret=settings.GOOGLE_CLIENT_SECRET
            )
            
            # Refresh token if expired
            if creds.expired and refresh_token:
                creds.refresh(Request())
            
            service = build('calendar', 'v3', credentials=creds)
            return service
        except Exception as e:
            print(f"Calendar service error: {str(e)}")
            return None
    
    @staticmethod
    def create_event(
        access_token: str,
        refresh_token: Optional[str],
        summary: str,
        description: str,
        start_time: datetime,
        end_time: datetime,
        attendee_email: Optional[str] = None
    ) -> Optional[str]:
        """Create a calendar event and return event ID"""
        service = GoogleCalendarService.get_calendar_service(access_token, refresh_token)
        if not service:
            print("Calendar service not available")
            return None
        
        try:
            event = {
                'summary': summary,
                'description': description,
                'start': {
                    'dateTime': start_time.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': end_time.isoformat(),
                    'timeZone': 'UTC',
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'email', 'minutes': 24 * 60},  # 1 day before
                        {'method': 'popup', 'minutes': 60},  # 1 hour before
                    ],
                },
            }
            
            if attendee_email:
                event['attendees'] = [{'email': attendee_email}]
            
            created_event = service.events().insert(
                calendarId='primary',
                body=event,
                sendUpdates='all'
            ).execute()
            
            return created_event.get('id')
            
        except Exception as e:
            print(f"Error creating calendar event: {str(e)}")
            return None
    
    @staticmethod
    def update_event(
        access_token: str,
        refresh_token: Optional[str],
        event_id: str,
        summary: str,
        description: str,
        start_time: datetime,
        end_time: datetime
    ) -> bool:
        """Update an existing calendar event"""
        service = GoogleCalendarService.get_calendar_service(access_token, refresh_token)
        if not service or not event_id:
            return False
        
        try:
            event = service.events().get(
                calendarId='primary',
                eventId=event_id
            ).execute()
            
            event['summary'] = summary
            event['description'] = description
            event['start'] = {
                'dateTime': start_time.isoformat(),
                'timeZone': 'UTC',
            }
            event['end'] = {
                'dateTime': end_time.isoformat(),
                'timeZone': 'UTC',
            }
            
            service.events().update(
                calendarId='primary',
                eventId=event_id,
                body=event,
                sendUpdates='all'
            ).execute()
            
            return True
            
        except Exception as e:
            print(f"Error updating calendar event: {str(e)}")
            return False
    
    @staticmethod
    def delete_event(
        access_token: str,
        refresh_token: Optional[str],
        event_id: str
    ) -> bool:
        """Delete a calendar event"""
        service = GoogleCalendarService.get_calendar_service(access_token, refresh_token)
        if not service or not event_id:
            return False
        
        try:
            service.events().delete(
                calendarId='primary',
                eventId=event_id,
                sendUpdates='all'
            ).execute()
            return True
            
        except Exception as e:
            print(f"Error deleting calendar event: {str(e)}")
            return False
    
    @staticmethod
    def create_appointment_events(
        patient_access_token: str,
        patient_refresh_token: Optional[str],
        doctor_access_token: str,
        doctor_refresh_token: Optional[str],
        patient_name: str,
        doctor_name: str,
        appointment_datetime: datetime,
        duration_minutes: int = 30
    ) -> Dict[str, Optional[str]]:
        """
        Create calendar events for both patient and doctor
        Returns: {"patient_event_id": str, "doctor_event_id": str}
        """
        end_time = appointment_datetime + timedelta(minutes=duration_minutes)
        
        # Create patient's calendar event
        patient_event_id = None
        if patient_access_token:
            patient_event_id = GoogleCalendarService.create_event(
                access_token=patient_access_token,
                refresh_token=patient_refresh_token,
                summary=f"Doctor Appointment with Dr. {doctor_name}",
                description=f"Appointment with Dr. {doctor_name}",
                start_time=appointment_datetime,
                end_time=end_time
            )
        
        # Create doctor's calendar event
        doctor_event_id = None
        if doctor_access_token:
            doctor_event_id = GoogleCalendarService.create_event(
                access_token=doctor_access_token,
                refresh_token=doctor_refresh_token,
                summary=f"Patient Appointment: {patient_name}",
                description=f"Appointment with {patient_name}",
                start_time=appointment_datetime,
                end_time=end_time
            )
        
        return {
            "patient_event_id": patient_event_id,
            "doctor_event_id": doctor_event_id
        }
