"""Notification daemon for background reminders"""
import time
from datetime import datetime
import signal
import sys
from .termux_api import TermuxAPI
from ..database.db import get_db
from ..utils.config import get_settings


class NotificationDaemon:
    """Background daemon for checking and sending reminders"""
    
    def __init__(self):
        self.termux = TermuxAPI()
        self.db = get_db()
        self.settings = get_settings()
        self.check_interval = getattr(self.settings, 'notification_check_interval', 300)
        self.running = True
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.shutdown)
        signal.signal(signal.SIGTERM, self.shutdown)
    
    def shutdown(self, signum, frame):
        """Graceful shutdown"""
        print("\nShutting down notification daemon...")
        self.running = False
        sys.exit(0)
    
    def run(self):
        """Run background daemon"""
        print(f"Notification daemon started")
        print(f"Check interval: {self.check_interval} seconds")
        print("Press Ctrl+C to stop\n")
        
        while self.running:
            try:
                self.check_reminders()
                time.sleep(self.check_interval)
            except Exception as e:
                print(f"Error in daemon: {e}")
                time.sleep(self.check_interval)
    
    def check_reminders(self):
        """Check for pending reminders"""
        from ..modules.reminders import ReminderManager
        
        try:
            with self.db.session_scope() as session:
                manager = ReminderManager(session)
                pending = manager.get_pending_reminders()
                
                if pending:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Found {len(pending)} pending reminders")
                
                for reminder in pending:
                    self.send_reminder_notification(reminder)
                    manager.mark_as_sent(reminder.id)
                    time.sleep(2)  # Delay between notifications
                    
        except Exception as e:
            print(f"Error checking reminders: {e}")
    
    def send_reminder_notification(self, reminder):
        """Send reminder notification"""
        try:
            # Android notification
            self.termux.send_notification(
                title=f"Напоминание: {reminder.title}",
                content=reminder.description or "",
                priority='high'
            )
            
            # Voice notification
            message = f"Напоминание: {reminder.title}"
            if reminder.description:
                message += f". {reminder.description}"
            
            self.termux.text_to_speech(message)
            
            # Vibrate
            self.termux.vibrate(500)
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Sent: {reminder.title}")
            
        except Exception as e:
            print(f"Error sending notification: {e}")
