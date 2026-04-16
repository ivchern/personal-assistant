"""Tasks module"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from rich.console import Console
from rich.table import Table
import typer

from ..database.db import get_db
from ..database.models import Task, TaskStatus
from ..utils.helpers import parse_datetime, humanize_datetime

console = Console()


class TaskManager:
    """Manager for regular tasks"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        deadline: Optional[datetime] = None
    ) -> Task:
        """Create new task"""
        task = Task(
            title=title,
            description=description,
            deadline=deadline,
            status=TaskStatus.TODO.value
        )
        self.session.add(task)
        self.session.commit()
        return task
    
    def get_tasks(
        self,
        status: Optional[str] = None,
        include_completed: bool = False
    ) -> List[Task]:
        """Get tasks"""
        query = self.session.query(Task)
        
        if status:
            query = query.filter(Task.status == status)
        elif not include_completed:
            query = query.filter(Task.status != TaskStatus.DONE.value)
        
        return query.order_by(Task.deadline.asc().nullslast()).all()
    
    def get_task(self, task_id: int) -> Optional[Task]:
        """Get task by ID"""
        return self.session.query(Task).filter(Task.id == task_id).first()
    
    def update_task(self, task_id: int, **kwargs) -> Optional[Task]:
        """Update task"""
        task = self.get_task(task_id)
        if task:
            for key, value in kwargs.items():
                if hasattr(task, key) and value is not None:
                    setattr(task, key, value)
            self.session.commit()
        return task
    
    def complete_task(self, task_id: int) -> Optional[Task]:
        """Mark task as completed"""
        task = self.get_task(task_id)
        if task:
            task.status = TaskStatus.DONE.value
            task.completed_at = datetime.utcnow()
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


def display_tasks(tasks: List[Task]):
    """Display tasks in table format"""
    if not tasks:
        console.print("[yellow]Нет задач[/yellow]")
        return
    
    table = Table(title="Задачи")
    table.add_column("ID", style="cyan")
    table.add_column("Название", style="green")
    table.add_column("Статус", style="yellow")
    table.add_column("Дедлайн", style="red")
    table.add_column("Создано", style="blue")
    
    for task in tasks:
        status_symbol = {
            TaskStatus.TODO.value: "[ ]",
            TaskStatus.IN_PROGRESS.value: "[~]",
            TaskStatus.DONE.value: "[+]",
            TaskStatus.CANCELLED.value: "[x]"
        }.get(task.status, "")
        
        table.add_row(
            str(task.id),
            task.title,
            f"{status_symbol} {task.status}",
            humanize_datetime(task.deadline) if task.deadline else "-",
            humanize_datetime(task.created_at)
        )
    
    console.print(table)


# CLI commands
from ..main import task_app


@task_app.command("add")
def add_task(
    title: str = typer.Argument(..., help="Название задачи"),
    deadline: Optional[str] = typer.Option(None, "--deadline", "-d", help="Дедлайн (YYYY-MM-DD HH:MM)"),
    description: Optional[str] = typer.Option(None, "--desc", help="Описание")
):
    """Добавить задачу"""
    deadline_dt = parse_datetime(deadline) if deadline else None
    
    db = get_db()
    with db.session_scope() as session:
        manager = TaskManager(session)
        task = manager.create_task(
            title=title,
            description=description,
            deadline=deadline_dt
        )
        console.print(f"[green]OK[/green] Задача создана (ID: {task.id})")


@task_app.command("list")
def list_tasks(
    status: Optional[str] = typer.Option(None, "--status", "-s", help="Фильтр по статусу"),
    all: bool = typer.Option(False, "--all", "-a", help="Показать все, включая завершенные")
):
    """Показать список задач"""
    db = get_db()
    with db.session_scope() as session:
        manager = TaskManager(session)
        tasks = manager.get_tasks(status=status, include_completed=all)
        display_tasks(tasks)


@task_app.command("done")
def complete_task(task_id: int = typer.Argument(..., help="ID задачи")):
    """Отметить задачу как выполненную"""
    db = get_db()
    with db.session_scope() as session:
        manager = TaskManager(session)
        task = manager.complete_task(task_id)
        if task:
            console.print(f"[green]OK[/green] Задача {task_id} выполнена")
        else:
            console.print(f"[red]Ошибка:[/red] Задача {task_id} не найдена")


@task_app.command("delete")
def delete_task(task_id: int = typer.Argument(..., help="ID задачи")):
    """Удалить задачу"""
    db = get_db()
    with db.session_scope() as session:
        manager = TaskManager(session)
        if manager.delete_task(task_id):
            console.print(f"[green]OK[/green] Задача {task_id} удалена")
        else:
            console.print(f"[red]Ошибка:[/red] Задача {task_id} не найдена")


@task_app.command("start")
def start_task(task_id: int = typer.Argument(..., help="ID задачи")):
    """Начать работу над задачей"""
    db = get_db()
    with db.session_scope() as session:
        manager = TaskManager(session)
        task = manager.update_task(task_id, status=TaskStatus.IN_PROGRESS.value)
        if task:
            console.print(f"[green]OK[/green] Работа над задачей {task_id} начата")
        else:
            console.print(f"[red]Ошибка:[/red] Задача {task_id} не найдена")
