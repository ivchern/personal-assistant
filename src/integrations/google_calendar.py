"""Google Calendar integration"""
import os
import pickle
from datetime import datetime, timedelta
from typing import List, Optional
from pathlib import Path

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    pass

from ..database.db import get_db
from ..database.models import Event
from ..modules.calendar import CalendarManager
from ..utils.config import get_config_dir

SCOPES = ['https://www.googleapis.com/auth/calendar']


class GoogleCalendarIntegration:
    """Google Calendar integration"""
    
    def __init__(self):
        self.creds = None
        self.service = None
        self.token_path = get_config_dir() / "google_token.pickle"
        self.credentials_path = get_config_dir() / "google_credentials.json"
    
    def authenticate(self):
        """Authenticate with Google Calendar"""
        if self.token_path.exists():
            with open(self.token_path, 'rb') as token:
                self.creds = pickle.load(token)
        
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not self.credentials_path.exists():
                    raise FileNotFoundError(
                        f"Файл credentials не найден: {self.credentials_path}\n"
                        "Скачайте credentials.json из Google Cloud Console"
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_path), SCOPES
                )
                self.creds = flow.run_local_server(port=0)
            
            with open(self.token_path, 'wb') as token:
                pickle.dump(self.creds, token)
        
        self.service = build('calendar', 'v3', credentials=self.creds)
    
    def sync_from_google(self, days_ahead: int = 30) -> List[Event]:
        """Sync events from Google Calendar to local database"""
        if not self.service:
            self.authenticate()
        
        now = datetime.utcnow().isoformat() + 'Z'
        end = (datetime.utcnow() + timedelta(days=days_ahead)).isoformat() + 'Z'
        
        try:
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=now,
                timeMax=end,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            google_events = events_result.get('items', [])
            
            db = get_db()
            synced_events = []
            
            with db.session_scope() as session:
                manager = CalendarManager(session)
                
                for g_event in google_events:
                    start = g_event['start'].get('dateTime', g_event['start'].get('date'))
                    end = g_event['end'].get('dateTime', g_event['end'].get('date'))
                    
                    start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
                    end_dt = datetime.fromisoformat(end.replace('Z', '+00:00')) if end else None
                    
                    # Check if event already exists
                    existing = session.query(Event).filter(
                        Event.google_calendar_id == g_event['id']
                    ).first()
                    
                    if existing:
                        # Update existing event
                        manager.update_event(
                            existing.id,
                            title=g_event.get('summary', 'Без названия'),
                            description=g_event.get('description'),
                            start_time=start_dt,
                            end_time=end_dt,
                            location=g_event.get('location')
                        )
                        synced_events.append(existing)
                    else:
                        # Create new event
                        event = manager.create_event(
                            title=g_event.get('summary', 'Без названия'),
                            start_time=start_dt,
                            end_time=end_dt,
                            description=g_event.get('description'),
                            location=g_event.get('location')
                        )
                        event.google_calendar_id = g_event['id']
                        session.commit()
                        synced_events.append(event)
            
            return synced_events
        
        except HttpError as error:
            raise Exception(f'Ошибка Google Calendar API: {error}')
    
    def sync_to_google(self, event: Event):
        """Sync local event to Google Calendar"""
        if not self.service:
            self.authenticate()
        
        google_event = {
            'summary': event.title,
            'description': event.description,
            'start': {
                'dateTime': event.start_time.isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': event.end_time.isoformat() if event.end_time else event.start_time.isoformat(),
                'timeZone': 'UTC',
            },
        }
        
        if event.location:
            google_event['location'] = event.location
        
        try:
            if event.google_calendar_id:
                # Update existing event
                result = self.service.events().update(
                    calendarId='primary',
                    eventId=event.google_calendar_id,
                    body=google_event
                ).execute()
            else:
                # Create new event
                result = self.service.events().insert(
                    calendarId='primary',
                    body=google_event
                ).execute()
                
                # Save Google Calendar ID
                db = get_db()
                with db.session_scope() as session:
                    db_event = session.query(Event).filter(Event.id == event.id).first()
                    if db_event:
                        db_event.google_calendar_id = result['id']
            
            return result
        
        except HttpError as error:
            raise Exception(f'Ошибка Google Calendar API: {error}')
    
    def delete_from_google(self, event: Event):
        """Delete event from Google Calendar"""
        if not self.service:
            self.authenticate()
        
        if not event.google_calendar_id:
            return
        
        try:
            self.service.events().delete(
                calendarId='primary',
                eventId=event.google_calendar_id
            ).execute()
        except HttpError as error:
            raise Exception(f'Ошибка Google Calendar API: {error}')
