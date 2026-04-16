"""Calendar and events module"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from rich.console import Console
from rich.table import Table
import typer

from ..database.db import get_db
from ..database.models import Event
from ..utils.helpers import parse_datetime, format_datetime, humanize_datetime

console = Console()


class CalendarManager:
    """Manager for calendar events"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_event(
        self,
        title: str,
        start_time: datetime,
        end_time: Optional[datetime] = None,
        description: Optional[str] = None,
        location: Optional[str] = None
    ) -> Event:
        """Create new event"""
        event = Event(
            title=title,
            start_time=start_time,
            end_time=end_time,
            description=description,
            location=location
        )
        self.session.add(event)
        self.session.commit()
        return event
    
    def get_events(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[Event]:
        """Get events in date range"""
        query = self.session.query(Event)
        
        if start_date:
            query = query.filter(Event.start_time >= start_date)
        if end_date:
            query = query.filter(Event.start_time <= end_date)
        
        return query.order_by(Event.start_time).all()
    
    def get_event(self, event_id: int) -> Optional[Event]:
        """Get event by ID"""
        return self.session.query(Event).filter(Event.id == event_id).first()
    
    def update_event(self, event_id: int, **kwargs) -> Optional[Event]:
        """Update event"""
        event = self.get_event(event_id)
        if event:
            for key, value in kwargs.items():
                if hasattr(event, key) and value is not None:
                    setattr(event, key, value)
            self.session.commit()
        return event
    
    def delete_event(self, event_id: int) -> bool:
        """Delete event"""
        event = self.get_event(event_id)
        if event:
            self.session.delete(event)
            self.session.commit()
            return True
        return False


def display_events(events: List[Event]):
    """Display events in table format"""
    if not events:
        console.print("[yellow]Нет событий[/yellow]")
        return
    
    table = Table(title="События")
    table.add_column("ID", style="cyan")
    table.add_column("Название", style="green")
    table.add_column("Начало", style="blue")
    table.add_column("Конец", style="blue")
    table.add_column("Место", style="magenta")
    
    for event in events:
        table.add_row(
            str(event.id),
            event.title,
            humanize_datetime(event.start_time),
            humanize_datetime(event.end_time) if event.end_time else "-",
            event.location or "-"
        )
    
    console.print(table)


# CLI commands
from ..main import event_app


@event_app.command("add")
def add_event(
    title: str = typer.Argument(..., help="Название события"),
    start: str = typer.Option(..., "--start", "-s", help="Время начала (YYYY-MM-DD HH:MM)"),
    end: Optional[str] = typer.Option(None, "--end", "-e", help="Время окончания"),
    description: Optional[str] = typer.Option(None, "--desc", "-d", help="Описание"),
    location: Optional[str] = typer.Option(None, "--location", "-l", help="Место")
):
    """Добавить событие в календарь"""
    start_time = parse_datetime(start)
    if not start_time:
        console.print("[red]Ошибка:[/red] Неверный формат времени начала")
        raise typer.Exit(1)
    
    end_time = parse_datetime(end) if end else None
    
    db = get_db()
    with db.session_scope() as session:
        manager = CalendarManager(session)
        event = manager.create_event(
            title=title,
            start_time=start_time,
            end_time=end_time,
            description=description,
            location=location
        )
        console.print(f"[green]OK[/green] Событие создано (ID: {event.id})")


@event_app.command("list")
def list_events(
    start: Optional[str] = typer.Option(None, "--start", "-s", help="Начало периода"),
    end: Optional[str] = typer.Option(None, "--end", "-e", help="Конец периода")
):
    """Показать список событий"""
    start_date = parse_datetime(start) if start else None
    end_date = parse_datetime(end) if end else None
    
    db = get_db()
    with db.session_scope() as session:
        manager = CalendarManager(session)
        events = manager.get_events(start_date, end_date)
        display_events(events)


@event_app.command("delete")
def delete_event(event_id: int = typer.Argument(..., help="ID события")):
    """Удалить событие"""
    db = get_db()
    with db.session_scope() as session:
        manager = CalendarManager(session)
        if manager.delete_event(event_id):
            console.print(f"[green]OK[/green] Событие {event_id} удалено")
        else:
            console.print(f"[red]Ошибка:[/red] Событие {event_id} не найдено")
