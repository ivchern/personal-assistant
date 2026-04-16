"""Telegram integration for notifications"""
import asyncio
from typing import Optional
from datetime import datetime

try:
    from telegram import Bot
    from telegram.error import TelegramError
except ImportError:
    Bot = None
    TelegramError = Exception

from ..utils.config import get_settings


class TelegramNotifier:
    """Telegram bot for sending notifications"""
    
    def __init__(self, token: Optional[str] = None, chat_id: Optional[str] = None):
        if Bot is None:
            raise ImportError("python-telegram-bot не установлен. Установите: pip install python-telegram-bot")
        
        settings = get_settings()
        self.token = token or settings.telegram_bot_token
        self.chat_id = chat_id or settings.telegram_chat_id
        
        if not self.token or not self.chat_id:
            raise ValueError("Telegram bot token и chat_id должны быть настроены")
        
        self.bot = Bot(token=self.token)
    
    async def send_message(self, message: str, parse_mode: str = "HTML") -> bool:
        """Send message to Telegram"""
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode=parse_mode
            )
            return True
        except TelegramError as e:
            print(f"Ошибка отправки в Telegram: {e}")
            return False
    
    def send_message_sync(self, message: str, parse_mode: str = "HTML") -> bool:
        """Send message synchronously"""
        return asyncio.run(self.send_message(message, parse_mode))
    
    async def send_reminder(self, title: str, description: Optional[str] = None):
        """Send reminder notification"""
        message = f"🔔 <b>Напоминание</b>\n\n"
        message += f"<b>{title}</b>\n"
        if description:
            message += f"\n{description}"
        
        return await self.send_message(message)
    
    async def send_event_notification(self, event_title: str, start_time: datetime, location: Optional[str] = None):
        """Send event notification"""
        message = f"📅 <b>Событие</b>\n\n"
        message += f"<b>{event_title}</b>\n"
        message += f"⏰ {start_time.strftime('%d.%m.%Y %H:%M')}\n"
        if location:
            message += f"📍 {location}"
        
        return await self.send_message(message)
    
    async def send_task_notification(self, task_title: str, deadline: Optional[datetime] = None):
        """Send task notification"""
        message = f"✅ <b>Задача</b>\n\n"
        message += f"<b>{task_title}</b>\n"
        if deadline:
            message += f"⏰ Дедлайн: {deadline.strftime('%d.%m.%Y %H:%M')}"
        
        return await self.send_message(message)
    
    async def send_daily_summary(self, events_count: int, tasks_count: int, flexible_tasks_count: int):
        """Send daily summary"""
        message = f"📊 <b>Сводка на сегодня</b>\n\n"
        message += f"📅 События: {events_count}\n"
        message += f"✅ Задачи: {tasks_count}\n"
        message += f"🔄 Гибкие задачи: {flexible_tasks_count}\n"
        
        return await self.send_message(message)


def send_telegram_notification(message: str) -> bool:
    """Helper function to send notification"""
    try:
        settings = get_settings()
        if not settings.telegram_enabled:
            return False
        
        notifier = TelegramNotifier()
        return notifier.send_message_sync(message)
    except Exception as e:
        print(f"Ошибка отправки уведомления: {e}")
        return False
