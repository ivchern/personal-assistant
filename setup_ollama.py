#!/usr/bin/env python3
"""
Скрипт для проверки и настройки Ollama с Gemma
"""
import sys
import subprocess
import requests
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()


def check_ollama_installed():
    """Проверить, установлен ли Ollama"""
    try:
        result = subprocess.run(['ollama', '--version'], 
                              capture_output=True, 
                              text=True,
                              timeout=5)
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def check_ollama_running():
    """Проверить, запущен ли Ollama"""
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=2)
        return response.status_code == 200
    except:
        return False


def get_installed_models():
    """Получить список установленных моделей"""
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=2)
        if response.status_code == 200:
            data = response.json()
            return [model['name'] for model in data.get('models', [])]
        return []
    except:
        return []


def pull_model(model_name):
    """Скачать модель Ollama"""
    console.print(f"\n[yellow]Скачивание модели {model_name}...[/yellow]")
    console.print("[dim]Это может занять несколько минут...[/dim]\n")
    
    try:
        process = subprocess.Popen(
            ['ollama', 'pull', model_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        for line in process.stdout:
            console.print(line.strip())
        
        process.wait()
        
        if process.returncode == 0:
            console.print(f"\n[green]OK[/green] Модель {model_name} установлена")
            return True
        else:
            console.print(f"\n[red]Ошибка при установке модели[/red]")
            return False
            
    except Exception as e:
        console.print(f"\n[red]Ошибка:[/red] {e}")
        return False


def main():
    console.print("\n[bold cyan]Настройка Ollama для Personal Assistant[/bold cyan]\n")
    
    # Шаг 1: Проверка установки Ollama
    console.print("[bold]1. Проверка установки Ollama...[/bold]")
    
    if not check_ollama_installed():
        console.print("[red]✗[/red] Ollama не установлен\n")
        console.print("[yellow]Установите Ollama:[/yellow]")
        console.print("  Windows: https://ollama.ai/download")
        console.print("  Linux:   curl -fsSL https://ollama.ai/install.sh | sh")
        console.print("  macOS:   brew install ollama")
        sys.exit(1)
    
    console.print("[green]✓[/green] Ollama установлен\n")
    
    # Шаг 2: Проверка запуска Ollama
    console.print("[bold]2. Проверка запуска Ollama...[/bold]")
    
    if not check_ollama_running():
        console.print("[red]✗[/red] Ollama не запущен\n")
        console.print("[yellow]Запустите Ollama:[/yellow]")
        console.print("  ollama serve")
        console.print("\nИли запустите этот скрипт снова после запуска Ollama")
        sys.exit(1)
    
    console.print("[green]✓[/green] Ollama запущен\n")
    
    # Шаг 3: Проверка установленных моделей
    console.print("[bold]3. Проверка установленных моделей...[/bold]")
    
    models = get_installed_models()
    
    if models:
        console.print(f"[green]✓[/green] Найдено моделей: {len(models)}")
        for model in models:
            console.print(f"  • {model}")
        console.print()
    else:
        console.print("[yellow]![/yellow] Нет установленных моделей\n")
    
    # Шаг 4: Установка Gemma 2B если нужно
    recommended_models = ['gemma:2b', 'gemma2:2b']
    has_gemma = any(model in models for model in recommended_models)
    
    if not has_gemma:
        console.print("[bold]4. Установка рекомендуемой модели...[/bold]")
        console.print("\n[cyan]Рекомендуемые модели:[/cyan]")
        console.print("  1. gemma:2b     - Быстрая, 2.7GB (рекомендуется)")
        console.print("  2. gemma:7b     - Более качественная, 5.2GB")
        console.print("  3. llama2:7b    - Meta Llama 2, 3.8GB")
        console.print("  4. phi:2.7b     - Маленькая и быстрая, 1.6GB")
        console.print("  5. Пропустить")
        
        choice = console.input("\n[bold]Выберите модель (1-5):[/bold] ").strip()
        
        model_map = {
            '1': 'gemma:2b',
            '2': 'gemma:7b',
            '3': 'llama2:7b',
            '4': 'phi:2.7b'
        }
        
        if choice in model_map:
            model_name = model_map[choice]
            if pull_model(model_name):
                console.print(f"\n[green]✓[/green] Модель {model_name} готова к использованию")
        elif choice == '5':
            console.print("\n[yellow]Установка пропущена[/yellow]")
        else:
            console.print("\n[red]Неверный выбор[/red]")
            sys.exit(1)
    else:
        console.print("[bold]4. Модель Gemma уже установлена[/bold]")
        console.print("[green]✓[/green] Готово к использованию\n")
    
    # Шаг 5: Тестовый запрос
    console.print("\n[bold]5. Тестовый запрос к AI...[/bold]")
    
    try:
        import ollama
        
        # Определить какую модель использовать
        test_model = None
        for model in recommended_models:
            if model in models:
                test_model = model
                break
        
        if not test_model and models:
            test_model = models[0]
        
        if test_model:
            console.print(f"[dim]Используется модель: {test_model}[/dim]")
            
            with console.status("[yellow]Отправка запроса...[/yellow]"):
                response = ollama.chat(
                    model=test_model,
                    messages=[
                        {'role': 'user', 'content': 'Привет! Ответь одним предложением.'}
                    ]
                )
            
            console.print(f"[green]✓[/green] Ответ получен:")
            console.print(f"[cyan]{response['message']['content']}[/cyan]\n")
        else:
            console.print("[yellow]![/yellow] Нет доступных моделей для теста\n")
            
    except Exception as e:
        console.print(f"[red]✗[/red] Ошибка при тестировании: {e}\n")
    
    # Итоговая информация
    console.print("\n[bold green]Настройка завершена![/bold green]\n")
    console.print("[cyan]Теперь вы можете использовать AI команды:[/cyan]")
    console.print("  python -m src ai test          # Проверить подключение")
    console.print("  python -m src ai models        # Показать модели")
    console.print("  python -m src ai chat -i       # Интерактивный чат")
    console.print("  python -m src ai analyze       # Анализ загруженности")
    console.print()
    console.print("[dim]Документация: OLLAMA_INTEGRATION.md[/dim]\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Прервано пользователем[/yellow]")
        sys.exit(0)
