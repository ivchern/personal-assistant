"""Flexible tasks module - tasks without strict deadlines"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from rich.console import Console
from rich.table import Table
import typer

from ..database.db import get_db
from ..database.models import FlexibleTask, Priority, TimeWindow, TaskStatus
from ..utils.helpers import humanize_datetime

console = Console()


class FlexibleTaskManager:
    """Manager for flexible tasks"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        context: Optional[str] = None,
        priority: str = Priority.SOMEDAY.value,
        time_window: str = TimeWindow.NO_DEADLINE.value
    ) -> FlexibleTask:
        """Create new flexible task"""
        task = FlexibleTask(
            title=title,
            description=description,
            context=context,
            priority=priority,
            time_window=time_window,
            status=TaskStatus.TODO.value
        )
        self.session.add(task)
        self.session.commit()
        return task
    
    def get_tasks(
        self,
        priority: Optional[str] = None,
        time_window: Optional[str] = None,
        status: Optional[str] = None,
        include_completed: bool = False
    ) -> List[FlexibleTask]:
        """Get flexible tasks"""
        query = self.session.query(FlexibleTask)
        
        if priority:
            query = query.filter(FlexibleTask.priority == priority)
        if time_window:
            query = query.filter(FlexibleTask.time_window == time_window)
        if status:
            query = query.filter(FlexibleTask.status == status)
        elif not include_completed:
            query = query.filter(FlexibleTask.status != TaskStatus.DONE.value)
        
        return query.order_by(
            FlexibleTask.priority.desc(),
            FlexibleTask.created_at.desc()
        ).all()
    
    def get_task(self, task_id: int) -> Optional[FlexibleTask]:
        """Get task by ID"""
        return self.session.query(FlexibleTask).filter(FlexibleTask.id == task_id).first()
    
    def update_task(self, task_id: int, **kwargs) -> Optional[FlexibleTask]:
        """Update task"""
        task = self.get_task(task_id)
        if task:
            for key, value in kwargs.items():
                if hasattr(task, key) and value is not None:
                    setattr(task, key, value)
            self.session.commit()
        return task
    
    def complete_task(self, task_id: int) -> Optional[FlexibleTask]:
        """Mark task as completed"""
        task = self.get_task(task_id)
        if task:
            task.status = TaskStatus.DONE.value
            task.completed_at = datetime.utcnow()
            self.session.commit()
        return task
    
    def set_ai_suggestion(self, task_id: int, suggested_date: datetime) -> Optional[FlexibleTask]:
        """Set AI suggested date for task"""
        task = self.get_task(task_id)
        if task:
            task.ai_suggested_date = suggested_date
            self.session.commit()
        return task
    
    def delete_task(self, task_id: int) -> bool:
        """Delete task"""
        task = self.get_task(task_id)
        if task:
            self.session.delete(task)
            self.session.commit()
            return True
        return False


def display_flexible_tasks(tasks: List[FlexibleTask]):
    """Display flexible tasks in table format"""
    if not tasks:
        console.print("[yellow]Нет гибких задач[/yellow]")
        return
    
    table = Table(title="Гибкие задачи")
    table.add_column("ID", style="cyan")
    table.add_column("Название", style="green")
    table.add_column("Приоритет", style="yellow")
    table.add_column("Окно", style="blue")
    table.add_column("AI предложение", style="magenta")
    table.add_column("Статус", style="white")
    
    priority_symbol = {
        Priority.URGENT.value: "[!]",
        Priority.SOON.value: "[~]",
        Priority.SOMEDAY.value: "[ ]"
    }
    
    for task in tasks:
        status_symbol = {
            TaskStatus.TODO.value: "[ ]",
            TaskStatus.IN_PROGRESS.value: "[~]",
            TaskStatus.DONE.value: "[+]"
        }.get(task.status, "")
        
        table.add_row(
            str(task.id),
            task.title,
            f"{priority_symbol.get(task.priority, '')} {task.priority}",
            task.time_window,
            humanize_datetime(task.ai_suggested_date) if task.ai_suggested_date else "-",
            f"{status_symbol} {task.status}"
        )
    
    console.print(table)


# CLI commands
from ..main import flex_app


@flex_app.command("add")
def add_flexible_task(
    title: str = typer.Argument(..., help="Название задачи"),
    priority: str = typer.Option("someday", "--priority", "-p", help="Приоритет (urgent/soon/someday)"),
    window: str = typer.Option("no_deadline", "--window", "-w", help="Временное окно"),
    description: Optional[str] = typer.Option(None, "--desc", "-d", help="Описание"),
    context: Optional[str] = typer.Option(None, "--context", "-c", help="Контекст для AI")
):
    """Добавить гибкую задачу без точного срока"""
    db = get_db()
    with db.session_scope() as session:
        manager = FlexibleTaskManager(session)
        task = manager.create_task(
            title=title,
            description=description,
            context=context,
            priority=priority,
            time_window=window
        )
        console.print(f"[green]OK[/green] Гибкая задача создана (ID: {task.id})")


@flex_app.command("list")
def list_flexible_tasks(
    priority: Optional[str] = typer.Option(None, "--priority", "-p", help="Фильтр по приоритету"),
    window: Optional[str] = typer.Option(None, "--window", "-w", help="Фильтр по временному окну"),
    all: bool = typer.Option(False, "--all", "-a", help="Показать все, включая завершенные")
):
    """Показать список гибких задач"""
    db = get_db()
    with db.session_scope() as session:
        manager = FlexibleTaskManager(session)
        tasks = manager.get_tasks(
            priority=priority,
            time_window=window,
            include_completed=all
        )
        display_flexible_tasks(tasks)


@flex_app.command("done")
def complete_flexible_task(task_id: int = typer.Argument(..., help="ID задачи")):
    """Отметить гибкую задачу как выполненную"""
    db = get_db()
    with db.session_scope() as session:
        manager = FlexibleTaskManager(session)
        task = manager.complete_task(task_id)
        if task:
            console.print(f"[green]OK[/green] Задача {task_id} выполнена")
        else:
            console.print(f"[red]Ошибка:[/red] Задача {task_id} не найдена")


@flex_app.command("priority")
def set_priority(
    task_id: int = typer.Argument(..., help="ID задачи"),
    priority: str = typer.Argument(..., help="Новый приоритет (urgent/soon/someday)")
):
    """Изменить приоритет задачи"""
    db = get_db()
    with db.session_scope() as session:
        manager = FlexibleTaskManager(session)
        task = manager.update_task(task_id, priority=priority)
        if task:
            console.print(f"[green]OK[/green] Приоритет задачи {task_id} изменен на {priority}")
        else:
            console.print(f"[red]Ошибка:[/red] Задача {task_id} не найдена")


@flex_app.command("delete")
def delete_flexible_task(task_id: int = typer.Argument(..., help="ID задачи")):
    """Удалить гибкую задачу"""
    db = get_db()
    with db.session_scope() as session:
        manager = FlexibleTaskManager(session)
        if manager.delete_task(task_id):
            console.print(f"[green]OK[/green] Задача {task_id} удалена")
        else:
            console.print(f"[red]Ошибка:[/red] Задача {task_id} не найдена")
