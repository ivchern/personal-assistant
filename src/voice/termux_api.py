"""Termux-API wrapper for Android integration"""
import subprocess
import json
from typing import Optional


class TermuxAPI:
    """Wrapper for Termux-API commands"""
    
    def __init__(self):
        self.available = self._check_availability()
    
    def _check_availability(self) -> bool:
        """Check if Termux-API is available"""
        try:
            subprocess.run(
                ['termux-tts-speak', '--help'],
                capture_output=True,
                timeout=2
            )
            return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def is_available(self) -> bool:
        """Check if Termux-API is available"""
        return self.available
    
    def speech_to_text(self, language: str = 'ru-RU') -> Optional[str]:
        """
        Recognize speech using Android STT
        
        Args:
            language: Language code (default: ru-RU)
        
        Returns:
            Recognized text or None on error
        """
        try:
            result = subprocess.run(
                ['termux-speech-to-text', '-l', language],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0 and result.stdout:
                data = json.loads(result.stdout)
                return data.get('text', '')
            
            return None
            
        except subprocess.TimeoutExpired:
            return None
        except json.JSONDecodeError:
            return None
        except Exception as e:
            print(f"STT error: {e}")
            return None
    
    def text_to_speech(
        self,
        text: str,
        language: str = 'ru-RU',
        rate: float = 1.0,
        pitch: float = 1.0
    ) -> bool:
        """
        Speak text using Android TTS
        
        Args:
            text: Text to speak
            language: Language code (default: ru-RU)
            rate: Speech rate (0.0-2.0, default: 1.0)
            pitch: Voice pitch (0.0-2.0, default: 1.0)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            subprocess.run(
                [
                    'termux-tts-speak',
                    '-l', language,
                    '-r', str(rate),
                    '-p', str(pitch),
                    text
                ],
                timeout=10
            )
            return True
            
        except Exception as e:
            print(f"TTS error: {e}")
            return False
    
    def send_notification(
        self,
        title: str,
        content: str,
        priority: str = 'default'
    ) -> bool:
        """
        Send Android notification
        
        Args:
            title: Notification title
            content: Notification content
            priority: Priority level (default, high, low)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            subprocess.run(
                [
                    'termux-notification',
                    '--title', title,
                    '--content', content,
                    '--priority', priority
                ],
                timeout=5
            )
            return True
            
        except Exception as e:
            print(f"Notification error: {e}")
            return False
    
    def vibrate(self, duration_ms: int = 500) -> bool:
        """
        Vibrate device
        
        Args:
            duration_ms: Vibration duration in milliseconds
        
        Returns:
            True if successful, False otherwise
        """
        try:
            subprocess.run(
                ['termux-vibrate', '-d', str(duration_ms)],
                timeout=2
            )
            return True
            
        except Exception as e:
            print(f"Vibrate error: {e}")
            return False
