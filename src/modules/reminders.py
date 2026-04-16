"""Reminders module"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from rich.console import Console
from rich.table import Table
import typer

from ..database.db import get_db
from ..database.models import Reminder
from ..utils.helpers import parse_datetime, parse_relative_time, humanize_datetime

console = Console()


class ReminderManager:
    """Manager for reminders"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_reminder(
        self,
        title: str,
        remind_at: datetime,
        description: Optional[str] = None,
        event_id: Optional[int] = None,
        task_id: Optional[int] = None
    ) -> Reminder:
        """Create new reminder"""
        reminder = Reminder(
            title=title,
            description=description,
            remind_at=remind_at,
            event_id=event_id,
            task_id=task_id
        )
        self.session.add(reminder)
        self.session.commit()
        return reminder
    
    def get_reminders(
        self,
        include_sent: bool = False,
        upcoming_only: bool = True
    ) -> List[Reminder]:
        """Get reminders"""
        query = self.session.query(Reminder)
        
        if not include_sent:
            query = query.filter(Reminder.is_sent == False)
        
        if upcoming_only:
            query = query.filter(Reminder.remind_at >= datetime.utcnow())
        
        return query.order_by(Reminder.remind_at).all()
    
    def get_reminder(self, reminder_id: int) -> Optional[Reminder]:
        """Get reminder by ID"""
        return self.session.query(Reminder).filter(Reminder.id == reminder_id).first()
    
    def get_pending_reminders(self) -> List[Reminder]:
        """Get reminders that should be sent now"""
        now = datetime.utcnow()
        return self.session.query(Reminder).filter(
            Reminder.is_sent == False,
            Reminder.remind_at <= now
        ).all()
    
    def mark_as_sent(self, reminder_id: int) -> Optional[Reminder]:
        """Mark reminder as sent"""
        reminder = self.get_reminder(reminder_id)
        if reminder:
            reminder.is_sent = True
            self.session.commit()
        return reminder
    
    def delete_reminder(self, reminder_id: int) -> bool:
        """Delete reminder"""
        reminder = self.get_reminder(reminder_id)
        if reminder:
            self.session.delete(reminder)
            self.session.commit()
            return True
        return False


def display_reminders(reminders: List[Reminder]):
    """Display reminders in table format"""
    if not reminders:
        console.print("[yellow]Нет напоминаний[/yellow]")
        return
    
    table = Table(title="Напоминания")
    table.add_column("ID", style="cyan")
    table.add_column("Название", style="green")
    table.add_column("Когда", style="yellow")
    table.add_column("Статус", style="blue")
    
    for reminder in reminders:
        status = "[+] Отправлено" if reminder.is_sent else "[ ] Ожидает"
        table.add_row(
            str(reminder.id),
            reminder.title,
            humanize_datetime(reminder.remind_at),
            status
        )
    
    console.print(table)


# CLI commands
from ..main import reminder_app


@reminder_app.command("add")
def add_reminder(
    title: str = typer.Argument(..., help="Название напоминания"),
    when: str = typer.Option(..., "--when", "-w", help="Когда напомнить (2h, 30m, 1d или дата)"),
    description: Optional[str] = typer.Option(None, "--desc", "-d", help="Описание")
):
    """Добавить напоминание"""
    # Try to parse as relative time first
    remind_at = parse_relative_time(when)
    
    # If not relative time, try to parse as datetime
    if not remind_at:
        remind_at = parse_datetime(when)
    
    if not remind_at:
        console.print("[red]Ошибка:[/red] Неверный формат времени")
        console.print("Используйте: 2h, 30m, 1d или YYYY-MM-DD HH:MM")
        raise typer.Exit(1)
    
    db = get_db()
    with db.session_scope() as session:
        manager = ReminderManager(session)
        reminder = manager.create_reminder(
            title=title,
            remind_at=remind_at,
            description=description
        )
        console.print(f"[green]OK[/green] Напоминание создано (ID: {reminder.id})")
        console.print(f"[blue]Напомню:[/blue] {humanize_datetime(remind_at)}")


@reminder_app.command("list")
def list_reminders(
    all: bool = typer.Option(False, "--all", "-a", help="Показать все, включая отправленные")
):
    """Показать список напоминаний"""
    db = get_db()
    with db.session_scope() as session:
        manager = ReminderManager(session)
        reminders = manager.get_reminders(include_sent=all)
        display_reminders(reminders)


@reminder_app.command("delete")
def delete_reminder(reminder_id: int = typer.Argument(..., help="ID напоминания")):
    """Удалить напоминание"""
    db = get_db()
    with db.session_scope() as session:
        manager = ReminderManager(session)
        if manager.delete_reminder(reminder_id):
            console.print(f"[green]OK[/green] Напоминание {reminder_id} удалено")
        else:
            console.print(f"[red]Ошибка:[/red] Напоминание {reminder_id} не найдено")


@reminder_app.command("check")
def check_reminders():
    """Проверить и показать просроченные напоминания"""
    db = get_db()
    with db.session_scope() as session:
        manager = ReminderManager(session)
        pending = manager.get_pending_reminders()
        
        if not pending:
            console.print("[green]Нет просроченных напоминаний[/green]")
            return
        
        console.print(f"[yellow]Найдено {len(pending)} напоминаний:[/yellow]\n")
        for reminder in pending:
            console.print(f"[bold]{reminder.title}[/bold]")
            if reminder.description:
                console.print(f"  {reminder.description}")
            console.print(f"  [dim]Время: {reminder.remind_at.strftime('%Y-%m-%d %H:%M')}[/dim]\n")
