"""Voice commands for CLI"""
import typer
from rich.console import Console

console = Console()


def register_voice_commands(voice_app: typer.Typer):
    """Register voice commands"""
    
    @voice_app.command("test")
    def voice_test():
        """Тестировать голосовой интерфейс"""
        from .termux_api import TermuxAPI
        
        termux = TermuxAPI()
        
        if not termux.is_available():
            console.print("[red]Ошибка:[/red] Termux-API недоступен")
            console.print("Установите: pkg install termux-api")
            raise typer.Exit(1)
        
        # Test STT
        console.print("[yellow]Тест распознавания речи...[/yellow]")
        console.print("Скажите что-нибудь...")
        text = termux.speech_to_text()
        
        if text:
            console.print(f"[green]Распознано:[/green] {text}")
        else:
            console.print("[red]Не удалось распознать речь[/red]")
        
        # Test TTS
        console.print("\n[yellow]Тест озвучивания...[/yellow]")
        termux.text_to_speech("Тест голосового вывода")
        
        # Test notification
        console.print("\n[yellow]Тест уведомлений...[/yellow]")
        termux.send_notification("Тест", "Тестовое уведомление")
        
        console.print("\n[green]Тест завершен[/green]")
    
    @voice_app.command("listen")
    def voice_listen(
        feedback: bool = typer.Option(True, "--feedback/--no-feedback", help="Озвучивать промежуточные сообщения")
    ):
        """Слушать одну голосовую команду"""
        from .voice_assistant import VoiceAssistant
        
        assistant = VoiceAssistant()
        assistant.listen_and_execute(feedback=feedback)
    
    @voice_app.command("chat")
    def voice_chat():
        """Голосовой чат (непрерывный режим)"""
        from .voice_assistant import VoiceAssistant
        from .termux_api import TermuxAPI
        
        assistant = VoiceAssistant()
        termux = TermuxAPI()
        
        console.print("[cyan]Голосовой чат запущен[/cyan]")
        console.print("Скажите 'выход' или 'стоп' для завершения\n")
        
        termux.text_to_speech("Голосовой чат запущен")
        
        while True:
            try:
                assistant.listen_and_execute(feedback=True)
                
                # Check if user wants to exit
                console.print("\n[dim]Продолжить? (скажите 'выход' для завершения)[/dim]")
                
            except KeyboardInterrupt:
                console.print("\n[yellow]Чат завершен[/yellow]")
                termux.text_to_speech("До свидания")
                break
    
    @voice_app.command("daemon")
    def voice_daemon():
        """Запустить фоновые уведомления"""
        from .notification_daemon import NotificationDaemon
        
        console.print("[cyan]Запуск фонового процесса уведомлений...[/cyan]")
        
        daemon = NotificationDaemon()
        daemon.run()
