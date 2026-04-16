"""Notes module"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from rich.console import Console
from rich.table import Table
from rich.markdown import Markdown
import typer

from ..database.db import get_db
from ..database.models import Note

console = Console()


class NoteManager:
    """Manager for notes"""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_note(
        self,
        title: str,
        content: str,
        tags: Optional[str] = None
    ) -> Note:
        """Create new note"""
        note = Note(
            title=title,
            content=content,
            tags=tags
        )
        self.session.add(note)
        self.session.commit()
        return note
    
    def get_notes(
        self,
        search: Optional[str] = None,
        tags: Optional[str] = None
    ) -> List[Note]:
        """Get notes"""
        query = self.session.query(Note)
        
        if search:
            query = query.filter(
                (Note.title.contains(search)) | (Note.content.contains(search))
            )
        
        if tags:
            query = query.filter(Note.tags.contains(tags))
        
        return query.order_by(Note.updated_at.desc()).all()
    
    def get_note(self, note_id: int) -> Optional[Note]:
        """Get note by ID"""
        return self.session.query(Note).filter(Note.id == note_id).first()
    
    def update_note(self, note_id: int, **kwargs) -> Optional[Note]:
        """Update note"""
        note = self.get_note(note_id)
        if note:
            for key, value in kwargs.items():
                if hasattr(note, key) and value is not None:
                    setattr(note, key, value)
            note.updated_at = datetime.utcnow()
            self.session.commit()
        return note
    
    def delete_note(self, note_id: int) -> bool:
        """Delete note"""
        note = self.get_note(note_id)
        if note:
            self.session.delete(note)
            self.session.commit()
            return True
        return False


def display_notes(notes: List[Note], show_content: bool = False):
    """Display notes in table format"""
    if not notes:
        console.print("[yellow]Нет заметок[/yellow]")
        return
    
    table = Table(title="Заметки")
    table.add_column("ID", style="cyan")
    table.add_column("Название", style="green")
    table.add_column("Теги", style="magenta")
    table.add_column("Обновлено", style="blue")
    
    if show_content:
        table.add_column("Содержание", style="white")
    
    for note in notes:
        row = [
            str(note.id),
            note.title,
            note.tags or "-",
            note.updated_at.strftime("%Y-%m-%d %H:%M")
        ]
        
        if show_content:
            content_preview = note.content[:50] + "..." if len(note.content) > 50 else note.content
            row.append(content_preview)
        
        table.add_row(*row)
    
    console.print(table)


# CLI commands
from ..main import note_app


@note_app.command("add")
def add_note(
    title: str = typer.Argument(..., help="Название заметки"),
    content: str = typer.Option(..., "--content", "-c", help="Содержание заметки"),
    tags: Optional[str] = typer.Option(None, "--tags", "-t", help="Теги через запятую")
):
    """Добавить заметку"""
    db = get_db()
    with db.session_scope() as session:
        manager = NoteManager(session)
        note = manager.create_note(
            title=title,
            content=content,
            tags=tags
        )
        console.print(f"[green]OK[/green] Заметка создана (ID: {note.id})")


@note_app.command("list")
def list_notes(
    search: Optional[str] = typer.Option(None, "--search", "-s", help="Поиск по тексту"),
    tags: Optional[str] = typer.Option(None, "--tags", "-t", help="Фильтр по тегам"),
    full: bool = typer.Option(False, "--full", "-f", help="Показать содержание")
):
    """Показать список заметок"""
    db = get_db()
    with db.session_scope() as session:
        manager = NoteManager(session)
        notes = manager.get_notes(search=search, tags=tags)
        display_notes(notes, show_content=full)


@note_app.command("show")
def show_note(note_id: int = typer.Argument(..., help="ID заметки")):
    """Показать полное содержание заметки"""
    db = get_db()
    with db.session_scope() as session:
        manager = NoteManager(session)
        note = manager.get_note(note_id)
        
        if not note:
            console.print(f"[red]Ошибка:[/red] Заметка {note_id} не найдена")
            return
        
        console.print(f"\n[bold cyan]ID:[/bold cyan] {note.id}")
        console.print(f"[bold green]Название:[/bold green] {note.title}")
        if note.tags:
            console.print(f"[bold magenta]Теги:[/bold magenta] {note.tags}")
        console.print(f"[bold blue]Создано:[/bold blue] {note.created_at.strftime('%Y-%m-%d %H:%M')}")
        console.print(f"[bold blue]Обновлено:[/bold blue] {note.updated_at.strftime('%Y-%m-%d %H:%M')}")
        console.print("\n[bold]Содержание:[/bold]")
        console.print(note.content)


@note_app.command("edit")
def edit_note(
    note_id: int = typer.Argument(..., help="ID заметки"),
    title: Optional[str] = typer.Option(None, "--title", help="Новое название"),
    content: Optional[str] = typer.Option(None, "--content", "-c", help="Новое содержание"),
    tags: Optional[str] = typer.Option(None, "--tags", "-t", help="Новые теги")
):
    """Редактировать заметку"""
    db = get_db()
    with db.session_scope() as session:
        manager = NoteManager(session)
        note = manager.update_note(
            note_id,
            title=title,
            content=content,
            tags=tags
        )
        if note:
            console.print(f"[green]OK[/green] Заметка {note_id} обновлена")
        else:
            console.print(f"[red]Ошибка:[/red] Заметка {note_id} не найдена")


@note_app.command("delete")
def delete_note(note_id: int = typer.Argument(..., help="ID заметки")):
    """Удалить заметку"""
    db = get_db()
    with db.session_scope() as session:
        manager = NoteManager(session)
        if manager.delete_note(note_id):
            console.print(f"[green]OK[/green] Заметка {note_id} удалена")
        else:
            console.print(f"[red]Ошибка:[/red] Заметка {note_id} не найдена")
