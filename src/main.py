"""Main CLI application"""
import typer
from rich.console import Console
from rich.table import Table
from typing import Optional
from datetime import datetime

from .database.db import get_db
from .utils.config import get_settings

app = typer.Typer(
    name="assistant",
    help="Личный ассистент для управления задачами, календарем и заметками",
    add_completion=False
)

console = Console()
settings = get_settings()

# Event commands
event_app = typer.Typer(help="Управление событиями календаря")
app.add_typer(event_app, name="event")

# Task commands
task_app = typer.Typer(help="Управление задачами")
app.add_typer(task_app, name="task")

# Flexible task commands
flex_app = typer.Typer(help="Управление гибкими задачами")
app.add_typer(flex_app, name="flex")

# Note commands
note_app = typer.Typer(help="Управление заметками")
app.add_typer(note_app, name="note")

# Reminder commands
reminder_app = typer.Typer(help="Управление напоминаниями")
app.add_typer(reminder_app, name="remind")

# AI commands
ai_app = typer.Typer(help="AI помощник")
app.add_typer(ai_app, name="ai")

# Voice commands
voice_app = typer.Typer(help="Голосовое управление")
app.add_typer(voice_app, name="voice")

# Import modules to register commands (must be after app creation)
from .modules import tasks, flexible_tasks, calendar, notes, reminders
from .ai import assistant
from .voice import commands as voice_commands

# Register voice commands
voice_commands.register_voice_commands(voice_app)


@app.command()
def init():
    """Инициализация приложения"""
    try:
        db = get_db()
        console.print("[green]OK[/green] База данных инициализирована")
        console.print(f"[blue]Путь к БД:[/blue] {db.db_path}")
        console.print("\n[yellow]Для начала работы используйте команды:[/yellow]")
        console.print("  assistant event add    - Добавить событие")
        console.print("  assistant task add     - Добавить задачу")
        console.print("  assistant note add     - Добавить заметку")
        console.print("  assistant ai chat      - Чат с AI помощником")
    except Exception as e:
        console.print(f"[red]Ошибка инициализации:[/red] {e}")
        raise typer.Exit(1)


@app.command()
def version():
    """Показать версию приложения"""
    from . import __version__
    console.print(f"Personal Assistant CLI v{__version__}")


def main():
    """Entry point"""
    app()


if __name__ == "__main__":
    main()
