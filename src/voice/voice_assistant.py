"""Voice Assistant - main coordinator"""
from typing import Optional
from .termux_api import TermuxAPI
from .llama_client import LlamaCppClient
from .command_parser import parse_voice_command
from .date_parser import parse_russian_date
from ..database.db import get_db
from ..utils.config import get_settings


def get_context_data():
    """Get current context data from database"""
    from ..database.models import Event, Task, FlexibleTask
    from datetime import datetime
    
    db = get_db()
    with db.session_scope() as session:
        events = session.query(Event).filter(Event.start_time >= datetime.now()).limit(10).all()
        tasks = session.query(Task).filter(Task.status != "done").limit(10).all()
        flexible_tasks = session.query(FlexibleTask).filter(FlexibleTask.status != "done").limit(10).all()
        
        return {
            "events": events,
            "tasks": tasks,
            "flexible_tasks": flexible_tasks
        }


class VoiceAssistant:
    """Main voice assistant coordinator"""
    
    def __init__(self):
        self.termux = TermuxAPI()
        self.llama = LlamaCppClient()
        self.db = get_db()
        self.settings = get_settings()
    
    def listen_and_execute(self, feedback: bool = True):
        """
        Listen to voice command and execute
        
        Args:
            feedback: Whether to speak intermediate messages
        """
        try:
            # Check availability
            if not self.termux.is_available():
                print("Ошибка: Termux-API недоступен")
                return
            
            if not self.llama.is_available():
                print("Ошибка: llama.cpp сервер недоступен")
                print("Запустите: llama-server -m models/gemma-2b.gguf")
                return
            
            # Listen
            if feedback:
                self.termux.text_to_speech("Слушаю")
            
            text = self.termux.speech_to_text()
            
            if not text:
                self.termux.text_to_speech("Не удалось распознать речь")
                return
            
            print(f"Распознано: {text}")
            
            # Confirm
            if feedback:
                self.termux.text_to_speech(f"Вы сказали: {text}")
            
            # Parse command
            if feedback:
                self.termux.text_to_speech("Обрабатываю")
            
            parsed = parse_voice_command(text, self.llama)
            print(f"Команда: {parsed['command']}, уверенность: {parsed['confidence']}")
            
            # Check confidence
            if parsed['confidence'] < 0.6:
                self.termux.text_to_speech("Не уверен что правильно понял. Повторите пожалуйста.")
                return
            
            # Execute
            result = self.execute_command(parsed)
            
            # Speak result
            self.termux.text_to_speech(result)
            print(f"Результат: {result}")
            
        except Exception as e:
            error_msg = f"Ошибка: {str(e)}"
            print(error_msg)
            self.termux.text_to_speech("Произошла ошибка")
    
    def execute_command(self, parsed: dict) -> str:
        """Execute parsed command"""
        command = parsed['command']
        params = parsed['params']
        
        # Parse dates if present
        if 'raw_dates' in parsed and parsed['raw_dates']:
            for date_str in parsed['raw_dates']:
                for key, value in params.items():
                    if value == date_str:
                        parsed_date = parse_russian_date(date_str)
                        if parsed_date:
                            params[key] = parsed_date
        
        # Route commands
        if command == 'task_add':
            return self.add_task(**params)
        elif command == 'task_list':
            return self.list_tasks()
        elif command == 'task_done':
            return self.complete_task(**params)
        elif command == 'note_add':
            return self.add_note(**params)
        elif command == 'note_list':
            return self.list_notes(**params)
        elif command == 'event_add':
            return self.add_event(**params)
        elif command == 'event_list':
            return self.list_events()
        elif command == 'remind_add':
            return self.add_reminder(**params)
        elif command == 'remind_list':
            return self.list_reminders()
        elif command == 'ai_chat':
            return self.ai_chat(**params)
        else:
            return f"Неизвестная команда: {command}"
    
    def add_task(self, title: str, deadline=None, description=None) -> str:
        """Add task"""
        from ..modules.tasks import TaskManager
        
        with self.db.session_scope() as session:
            manager = TaskManager(session)
            task = manager.create_task(
                title=title,
                deadline=deadline,
                description=description
            )
            
            deadline_str = ""
            if deadline:
                deadline_str = f" с дедлайном {deadline.strftime('%d %B в %H:%M')}"
            
            return f"Задача {title} добавлена{deadline_str}"
    
    def list_tasks(self) -> str:
        """List tasks"""
        from ..modules.tasks import TaskManager
        
        with self.db.session_scope() as session:
            manager = TaskManager(session)
            tasks = manager.get_tasks()
            
            if not tasks:
                return "У вас нет активных задач"
            
            result = f"У вас {len(tasks)} задач. "
            for i, task in enumerate(tasks[:5], 1):
                deadline_str = ""
                if task.deadline:
                    deadline_str = f", дедлайн {task.deadline.strftime('%d %B')}"
                result += f"{i}. {task.title}{deadline_str}. "
            
            if len(tasks) > 5:
                result += f"И еще {len(tasks) - 5} задач."
            
            return result
    
    def complete_task(self, task_id: int) -> str:
        """Complete task"""
        from ..modules.tasks import TaskManager
        
        with self.db.session_scope() as session:
            manager = TaskManager(session)
            task = manager.complete_task(task_id)
            
            if task:
                return f"Задача {task.title} отмечена как выполненная"
            else:
                return f"Задача с номером {task_id} не найдена"
    
    def add_note(self, title: str, content: str, tags: str = None) -> str:
        """Add note"""
        from ..modules.notes import NoteManager
        
        with self.db.session_scope() as session:
            manager = NoteManager(session)
            note = manager.create_note(
                title=title,
                content=content,
                tags=tags
            )
            
            return f"Заметка {title} добавлена"
    
    def list_notes(self, search: str = None, tags: str = None) -> str:
        """List notes"""
        from ..modules.notes import NoteManager
        
        with self.db.session_scope() as session:
            manager = NoteManager(session)
            notes = manager.get_notes(search=search, tags=tags)
            
            if not notes:
                return "У вас нет заметок"
            
            result = f"У вас {len(notes)} заметок. "
            for i, note in enumerate(notes[:5], 1):
                result += f"{i}. {note.title}. "
            
            if len(notes) > 5:
                result += f"И еще {len(notes) - 5} заметок."
            
            return result
    
    def add_event(self, title: str, start_time, location: str = None) -> str:
        """Add event"""
        from ..modules.calendar import CalendarManager
        
        with self.db.session_scope() as session:
            manager = CalendarManager(session)
            event = manager.create_event(
                title=title,
                start_time=start_time,
                location=location
            )
            
            location_str = ""
            if location:
                location_str = f" в {location}"
            
            return f"Событие {title} добавлено на {start_time.strftime('%d %B в %H:%M')}{location_str}"
    
    def list_events(self) -> str:
        """List events"""
        from ..modules.calendar import CalendarManager
        from datetime import datetime
        
        with self.db.session_scope() as session:
            manager = CalendarManager(session)
            events = manager.get_events(start_date=datetime.now())
            
            if not events:
                return "У вас нет предстоящих событий"
            
            result = f"У вас {len(events)} событий. "
            for i, event in enumerate(events[:5], 1):
                result += f"{i}. {event.title} {event.start_time.strftime('%d %B в %H:%M')}. "
            
            if len(events) > 5:
                result += f"И еще {len(events) - 5} событий."
            
            return result
    
    def add_reminder(self, title: str, when) -> str:
        """Add reminder"""
        from ..modules.reminders import ReminderManager
        
        with self.db.session_scope() as session:
            manager = ReminderManager(session)
            reminder = manager.create_reminder(
                title=title,
                remind_at=when
            )
            
            return f"Напоминание {title} добавлено на {when.strftime('%d %B в %H:%M')}"
    
    def list_reminders(self) -> str:
        """List reminders"""
        from ..modules.reminders import ReminderManager
        
        with self.db.session_scope() as session:
            manager = ReminderManager(session)
            reminders = manager.get_reminders()
            
            if not reminders:
                return "У вас нет напоминаний"
            
            result = f"У вас {len(reminders)} напоминаний. "
            for i, reminder in enumerate(reminders[:5], 1):
                result += f"{i}. {reminder.title} {reminder.remind_at.strftime('%d %B в %H:%M')}. "
            
            if len(reminders) > 5:
                result += f"И еще {len(reminders) - 5} напоминаний."
            
            return result
    
    def ai_chat(self, question: str) -> str:
        """Chat with AI"""
        from ..ai.assistant import AIAssistant
        
        assistant = AIAssistant()
        context = get_context_data()
        
        response = assistant.chat(question, context)
        
        # Limit length for TTS
        if len(response) > 500:
            response = response[:500] + "... Полный ответ смотрите на экране."
        
        return response
