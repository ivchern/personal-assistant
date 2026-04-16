"""Configuration management"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    database_path: Optional[str] = None
    
    # AI Settings
    ollama_host: str = Field(default="http://localhost:11434")
    ollama_model: str = Field(default="gemma:2b")
    ollama_temperature: float = Field(default=0.7)
    ollama_max_tokens: int = Field(default=512)
    
    # Google Calendar
    google_calendar_enabled: bool = Field(default=False)
    google_credentials_path: Optional[str] = None
    
    # Telegram
    telegram_enabled: bool = Field(default=False)
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    
    # Reminders
    reminder_check_interval: int = Field(default=60)  # seconds
    
    # Voice Settings
    voice_enabled: bool = Field(default=True)
    voice_language: str = Field(default="ru-RU")
    voice_tts_rate: float = Field(default=1.0)
    voice_tts_pitch: float = Field(default=1.0)
    voice_feedback: bool = Field(default=True)
    
    # Notification Settings
    notification_enabled: bool = Field(default=True)
    notification_check_interval: int = Field(default=300)  # 5 minutes
    notification_vibrate: bool = Field(default=True)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


def get_config_dir() -> Path:
    """Get configuration directory"""
    config_dir = Path.home() / ".personal-assistant"
    config_dir.mkdir(exist_ok=True)
    return config_dir


def get_settings() -> Settings:
    """Get application settings"""
    return Settings()
