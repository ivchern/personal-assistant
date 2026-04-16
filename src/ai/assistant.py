"""AI Assistant module using Ollama"""
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

try:
    import ollama
except ImportError:
    ollama = None

from ..database.db import get_db
from ..database.models import FlexibleTask, Task, Event
from ..modules.flexible_tasks import FlexibleTaskManager
from ..utils.config import get_settings

console = Console()


class AIAssistant:
    """AI Assistant using Ollama"""
    
    def __init__(self, model: str = None, host: str = None):
        if ollama is None:
            raise ImportError("Ollama не установлен. Установите: pip install ollama")
        
        settings = get_settings()
        self.model = model or settings.ollama_model
        self.host = host or settings.ollama_host
        self.temperature = settings.ollama_temperature
        self.max_tokens = settings.ollama_max_tokens
        self.client = ollama.Client(host=self.host)
        
    def check_connection(self) -> bool:
        """Check if Ollama is running"""
        try:
            self.client.list()
            return True
        except Exception:
            return False
    
    def list_models(self) -> list:
        """List available models"""
        try:
            models = self.client.list()
            return [m['name'] for m in models.get('models', [])]
        except Exception:
            return []
    
    def chat(self, message: str, context: Optional[Dict[str, Any]] = None, stream: bool = False) -> str:
        """Chat with AI assistant"""
        system_prompt = self._build_system_prompt(context)
        
        try:
            if stream:
                return self._chat_stream(message, system_prompt)
            else:
                response = self.client.chat(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    options={
                        "temperature": self.temperature,
                        "num_predict": self.max_tokens,
                    }
                )
                return response['message']['content']
        except Exception as e:
            return f"Ошибка при обращении к AI: {str(e)}"
    
    def _chat_stream(self, message: str, system_prompt: str):
        """Stream chat response"""
        full_response = ""
        try:
            stream = self.client.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                stream=True,
                options={
                    "temperature": self.temperature,
                    "num_predict": self.max_tokens,
                }
            )
            
            for chunk in stream:
                content = chunk['message']['content']
                full_response += content
                console.print(content, end='', style="cyan")
            
            console.print()  # New line after streaming
            return full_response
        except Exception as e:
            return f"Ошибка при стриминге: {str(e)}"
    
    def _build_system_prompt(self, context: Optional[Dict[str, Any]] = None) -> str:
        """Build system prompt with context"""
        prompt = """Ты - личный ассистент, который помогает управлять задачами, событиями и планами.
        
Твои возможности:
- Анализировать задачи и предлагать оптимальное время для их выполнения
- Помогать с приоритизацией задач
- Давать советы по планированию
- Отвечать на вопросы о задачах и событиях

Отвечай кратко и по делу. Используй русский язык."""
        
        if context:
            prompt += "\n\nТекущий контекст:\n"
            if "tasks" in context:
                prompt += f"Активных задач: {len(context['tasks'])}\n"
            if "events" in context:
                prompt += f"Предстоящих событий: {len(context['events'])}\n"
            if "flexible_tasks" in context:
                prompt += f"Гибких задач: {len(context['flexible_tasks'])}\n"
        
        return prompt
    
    def suggest_task_time(self, task: FlexibleTask, events: List[Event], tasks: List[Task]) -> str:
        """Suggest optimal time for flexible task"""
        context = {
            "task": {
                "title": task.title,
                "description": task.description,
                "context": task.context,
                "priority": task.priority,
                "time_window": task.time_window
            },
            "events": [{"title": e.title, "start": e.start_time.isoformat()} for e in events],
            "tasks": [{"title": t.title, "deadline": t.deadline.isoformat() if t.deadline else None} for t in tasks]
        }
        
        prompt = f"""Проанализируй задачу и предложи оптимальное время для её выполнения.

Задача: {task.title}
Описание: {task.description or 'Нет'}
Контекст: {task.context or 'Нет'}
Приоритет: {task.priority}
Временное окно: {task.time_window}

Предстоящие события: {len(events)}
Другие задачи: {len(tasks)}

Предложи конкретную дату и время, когда лучше выполнить эту задачу, учитывая загруженность."""
        
        return self.chat(prompt, context)
    
    def analyze_workload(self, events: List[Event], tasks: List[Task], flexible_tasks: List[FlexibleTask]) -> str:
        """Analyze current workload"""
        prompt = f"""Проанализируй текущую загруженность:

События: {len(events)}
Задачи с дедлайнами: {len(tasks)}
Гибкие задачи: {len(flexible_tasks)}

Дай краткий анализ загруженности и рекомендации по планированию."""
        
        context = {
            "events": events,
            "tasks": tasks,
            "flexible_tasks": flexible_tasks
        }
        
        return self.chat(prompt, context)


def get_context_data():
    """Get current context data from database"""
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


# CLI commands
from ..main import ai_app


@ai_app.command("models")
def list_models():
    """Показать доступные модели Ollama"""
    try:
        assistant = AIAssistant()
        
        if not assistant.check_connection():
            console.print("[red]Ошибка:[/red] Ollama не запущен")
            console.print("[yellow]Запустите Ollama:[/yellow] ollama serve")
            raise typer.Exit(1)
        
        models = assistant.list_models()
        
        if not models:
            console.print("[yellow]Нет установленных моделей[/yellow]")
            console.print("\n[blue]Установите модель:[/blue]")
            console.print("  ollama pull gemma:2b")
            console.print("  ollama pull gemma:7b")
            console.print("  ollama pull llama2:7b")
            return
        
        console.print(f"\n[green]Доступные модели ({len(models)}):[/green]")
        for model in models:
            marker = "[cyan]*[/cyan]" if model == assistant.model else " "
            console.print(f"  {marker} {model}")
        
        console.print(f"\n[blue]Текущая модель:[/blue] {assistant.model}")
        
    except ImportError as e:
        console.print(f"[red]Ошибка:[/red] {e}")
        raise typer.Exit(1)


@ai_app.command("test")
def test_connection():
    """Проверить подключение к Ollama"""
    try:
        assistant = AIAssistant()
        
        console.print("[yellow]Проверка подключения к Ollama...[/yellow]")
        
        if assistant.check_connection():
            console.print("[green]OK[/green] Ollama работает")
            console.print(f"[blue]Host:[/blue] {assistant.host}")
            console.print(f"[blue]Модель:[/blue] {assistant.model}")
            
            models = assistant.list_models()
            console.print(f"[blue]Доступно моделей:[/blue] {len(models)}")
            
            # Тестовый запрос
            console.print("\n[yellow]Отправка тестового запроса...[/yellow]")
            response = assistant.chat("Привет! Ответь одним словом.")
            console.print(f"[green]Ответ:[/green] {response}")
        else:
            console.print("[red]Ошибка:[/red] Ollama не отвечает")
            console.print("\n[yellow]Решение:[/yellow]")
            console.print("1. Установите Ollama: https://ollama.ai/download")
            console.print("2. Запустите: ollama serve")
            console.print("3. Установите модель: ollama pull gemma:2b")
            raise typer.Exit(1)
            
    except ImportError as e:
        console.print(f"[red]Ошибка:[/red] {e}")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]Ошибка:[/red] {e}")
        raise typer.Exit(1)


@ai_app.command("chat")
def chat_with_ai(
    message: str = typer.Argument(None, help="Сообщение для AI"),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Интерактивный режим"),
    stream: bool = typer.Option(False, "--stream", "-s", help="Потоковый вывод")
):
    """Чат с AI помощником"""
    try:
        assistant = AIAssistant()
        
        if not assistant.check_connection():
            console.print("[red]Ошибка:[/red] Ollama не запущен")
            console.print("[yellow]Запустите:[/yellow] ollama serve")
            raise typer.Exit(1)
            
    except ImportError as e:
        console.print(f"[red]Ошибка:[/red] {e}")
        raise typer.Exit(1)
    
    context = get_context_data()
    
    if interactive or not message:
        console.print(f"[bold cyan]AI Помощник ({assistant.model})[/bold cyan] (введите 'exit' для выхода)\n")
        
        while True:
            try:
                user_input = console.input("[bold green]Вы:[/bold green] ")
                if user_input.lower() in ['exit', 'quit', 'выход']:
                    break
                
                if stream:
                    console.print("[bold blue]AI:[/bold blue] ", end='')
                    assistant.chat(user_input, context, stream=True)
                else:
                    response = assistant.chat(user_input, context)
                    console.print(Panel(Markdown(response), title="AI", border_style="blue"))
                console.print()
            except KeyboardInterrupt:
                break
    else:
        if stream:
            console.print("[bold blue]AI:[/bold blue] ", end='')
            assistant.chat(message, context, stream=True)
        else:
            response = assistant.chat(message, context)
            console.print(Panel(Markdown(response), title="AI Ответ", border_style="blue"))


@ai_app.command("suggest")
def suggest_task_time(task_id: int = typer.Argument(..., help="ID гибкой задачи")):
    """Попросить AI предложить время для выполнения задачи"""
    try:
        assistant = AIAssistant()
    except ImportError as e:
        console.print(f"[red]Ошибка:[/red] {e}")
        raise typer.Exit(1)
    
    db = get_db()
    with db.session_scope() as session:
        manager = FlexibleTaskManager(session)
        task = manager.get_task(task_id)
        
        if not task:
            console.print(f"[red]Ошибка:[/red] Задача {task_id} не найдена")
            raise typer.Exit(1)
        
        events = session.query(Event).filter(Event.start_time >= datetime.now()).limit(20).all()
        tasks = session.query(Task).filter(Task.status != "done").all()
        
        console.print(f"[yellow]Анализирую задачу:[/yellow] {task.title}")
        suggestion = assistant.suggest_task_time(task, events, tasks)
        console.print(Panel(Markdown(suggestion), title="AI Рекомендация", border_style="green"))


@ai_app.command("analyze")
def analyze_workload():
    """Анализ текущей загруженности с помощью AI"""
    try:
        assistant = AIAssistant()
    except ImportError as e:
        console.print(f"[red]Ошибка:[/red] {e}")
        raise typer.Exit(1)
    
    context = get_context_data()
    
    console.print("[yellow]Анализирую вашу загруженность...[/yellow]\n")
    analysis = assistant.analyze_workload(
        context["events"],
        context["tasks"],
        context["flexible_tasks"]
    )
    console.print(Panel(Markdown(analysis), title="Анализ загруженности", border_style="cyan"))
