"""Command parser using Gemma AI"""
import json
import re
from typing import Dict, Optional
from .llama_client import LlamaCppClient


SYSTEM_PROMPT = """Ты - парсер голосовых команд для личного ассистента на русском языке.

Твоя задача: понять намерение пользователя и извлечь параметры.

ДОСТУПНЫЕ КОМАНДЫ:

1. task_add - добавить задачу
   Параметры: title (обязательно), deadline (опционально), description (опционально)

2. task_list - показать список задач

3. task_done - отметить задачу выполненной
   Параметры: task_id (номер задачи)

4. note_add - добавить заметку
   Параметры: title (обязательно), content (обязательно), tags (опционально)

5. note_list - показать заметки

6. event_add - добавить событие
   Параметры: title (обязательно), start_time (обязательно), location (опционально)

7. event_list - показать события

8. remind_add - добавить напоминание
   Параметры: title (обязательно), when (обязательно)

9. remind_list - показать напоминания

10. ai_chat - общий вопрос к AI
    Параметры: question (весь текст)

ФОРМАТ ОТВЕТА (СТРОГО JSON):
{
  "command": "название_команды",
  "params": {"параметр": "значение"},
  "confidence": 0.95,
  "raw_dates": ["завтра в 10 утра"]
}

ПРИМЕРЫ:

Вход: "добавь задачу купить молоко завтра в 10 утра"
Выход: {"command": "task_add", "params": {"title": "купить молоко", "deadline": "завтра в 10 утра"}, "confidence": 0.95, "raw_dates": ["завтра в 10 утра"]}

Вход: "покажи мои задачи"
Выход: {"command": "task_list", "params": {}, "confidence": 1.0, "raw_dates": []}

Вход: "задача 3 выполнена"
Выход: {"command": "task_done", "params": {"task_id": 3}, "confidence": 0.9, "raw_dates": []}

Вход: "напомни позвонить через 2 часа"
Выход: {"command": "remind_add", "params": {"title": "позвонить", "when": "через 2 часа"}, "confidence": 0.95, "raw_dates": ["через 2 часа"]}

Вход: "как лучше спланировать день"
Выход: {"command": "ai_chat", "params": {"question": "как лучше спланировать день"}, "confidence": 0.85, "raw_dates": []}

Теперь распарси команду:"""


def parse_voice_command(text: str, llama_client: LlamaCppClient) -> Dict:
    """
    Parse voice command using Gemma AI
    
    Args:
        text: Recognized text from STT
        llama_client: llama.cpp client
    
    Returns:
        {
            'command': 'task_add',
            'params': {'title': '...', 'deadline': '...'},
            'confidence': 0.95,
            'raw_dates': ['завтра в 10 утра']
        }
    """
    try:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ]
        
        response = llama_client.chat(messages, temperature=0.3, max_tokens=256)
        
        if not response:
            # Fallback - send to AI chat
            return {
                'command': 'ai_chat',
                'params': {'question': text},
                'confidence': 0.5,
                'raw_dates': []
            }
        
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            return result
        else:
            # Fallback
            return {
                'command': 'ai_chat',
                'params': {'question': text},
                'confidence': 0.5,
                'raw_dates': []
            }
            
    except json.JSONDecodeError:
        # JSON parsing failed - fallback to AI chat
        return {
            'command': 'ai_chat',
            'params': {'question': text},
            'confidence': 0.5,
            'raw_dates': []
        }
    except Exception as e:
        print(f"Command parsing error: {e}")
        return {
            'command': 'ai_chat',
            'params': {'question': text},
            'confidence': 0.3,
            'raw_dates': []
        }
