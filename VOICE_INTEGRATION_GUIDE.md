# Голосовая интеграция для Personal Assistant CLI на Android/Termux

## Обзор

Это руководство описывает возможности голосовой интеграции для Personal Assistant CLI на Android через Termux, используя Termux-API и Google Gemini API.

## Архитектура решения

```
┌─────────────────────────────────────────────────────────────┐
│                    Android/Termux                            │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐      ┌──────────────┐                     │
│  │ Termux-API   │      │ Personal     │                     │
│  │              │─────▶│ Assistant    │                     │
│  │ - STT        │      │ CLI          │                     │
│  │ - TTS        │      └──────┬───────┘                     │
│  └──────────────┘             │                              │
│                               │                              │
│                               ▼                              │
│                      ┌─────────────────┐                    │
│                      │ Google Gemini   │                    │
│                      │ API (новый SDK) │                    │
│                      └─────────────────┘                    │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## 1. Termux-API для голосового ввода/вывода

### 1.1 Установка Termux-API

```bash
# В Termux установите пакет termux-api
pkg install termux-api

# Также установите приложение Termux:API из F-Droid
# https://f-droid.org/packages/com.termux.api/
```

### 1.2 Speech-to-Text (STT)

**Команда:** `termux-speech-to-text`

```bash
# Базовое использование
termux-speech-to-text

# Вывод в файл
termux-speech-to-text > voice_input.txt

# Использование в Python
import subprocess
import json

def speech_to_text():
    """Распознавание речи через Termux API"""
    try:
        result = subprocess.run(
            ['termux-speech-to-text'],
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.stdout.strip()
    except subprocess.TimeoutExpired:
        return None
    except Exception as e:
        print(f"Ошибка STT: {e}")
        return None
```

### 1.3 Text-to-Speech (TTS)

**Команда:** `termux-tts-speak`

```bash
# Базовое использование
termux-tts-speak "Привет, я ваш ассистент"

# С указанием языка
termux-tts-speak -l ru-RU "Привет"

# С указанием движка
termux-tts-speak -e com.google.android.tts "Hello"

# Использование в Python
import subprocess

def text_to_speech(text, language='ru-RU'):
    """Озвучивание текста через Termux API"""
    try:
        subprocess.run(
            ['termux-tts-speak', '-l', language, text],
            check=True
        )
        return True
    except Exception as e:
        print(f"Ошибка TTS: {e}")
        return False
```

### 1.4 Проверка доступных TTS движков

```bash
# Список доступных TTS движков
termux-tts-engines
```

## 2. Google Gemini API - Мультимодальные возможности

### 2.1 Новый Google Gen AI SDK

**ВАЖНО:** Старый SDK `google-generativeai` устарел (deprecated с ноября 2025). Используйте новый SDK `google-genai`.

```bash
# Установка нового SDK
pip install google-genai

# Или с uv
uv pip install google-genai
```

### 2.2 Поддержка аудио в Gemini API

**Gemini 2.0+ поддерживает прямую обработку аудио:**

- Форматы: WAV, MP3, AIFF, AAC, OGG, FLAC
- Максимальная длительность: зависит от модели
- Можно передавать аудио напрямую без предварительного STT

### 2.3 Интеграция с Python

```python
from google import genai
from google.genai import types

# Создание клиента (Gemini Developer API)
client = genai.Client(api_key='YOUR_GEMINI_API_KEY')

# Вариант 1: Текстовый запрос (после STT)
def process_text_query(text):
    response = client.models.generate_content(
        model='gemini-2.0-flash-exp',
        contents=text,
        config=types.GenerateContentConfig(
            temperature=0.7,
            max_output_tokens=512,
        )
    )
    return response.text

# Вариант 2: Прямая обработка аудио (если поддерживается)
def process_audio_query(audio_file_path):
    """Обработка аудио напрямую через Gemini"""
    with open(audio_file_path, 'rb') as f:
        audio_bytes = f.read()
    
    response = client.models.generate_content(
        model='gemini-2.0-flash-exp',
        contents=[
            'Распознай речь и ответь на вопрос',
            types.Part.from_bytes(
                data=audio_bytes,
                mime_type='audio/wav'
            )
        ]
    )
    return response.text
```

### 2.4 Получение API ключа

1. Перейдите на https://aistudio.google.com/apikey
2. Создайте новый API ключ
3. Сохраните в `.env`:

```bash
GEMINI_API_KEY=your_api_key_here
```

## 3. Альтернативы для голосового ввода

### 3.1 OpenAI Whisper (локальное распознавание)

**Преимущества:**
- Работает офлайн
- Высокая точность
- Поддержка 99 языков

**Недостатки:**
- Требует много ресурсов (CPU/GPU)
- Медленнее на мобильных устройствах

```bash
# Установка
pip install openai-whisper

# Использование
import whisper

model = whisper.load_model("base")  # tiny, base, small, medium, large
result = model.transcribe("audio.mp3", language="ru")
print(result["text"])
```

**Рекомендуемые модели для Termux:**
- `tiny` - 39M параметров, ~1GB RAM, быстрая
- `base` - 74M параметров, ~1GB RAM, хороший баланс

### 3.2 Vosk (легковесная альтернатива)

```bash
pip install vosk

# Скачать модель для русского языка
wget https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip
unzip vosk-model-small-ru-0.22.zip
```

```python
from vosk import Model, KaldiRecognizer
import wave
import json

model = Model("vosk-model-small-ru-0.22")
wf = wave.open("audio.wav", "rb")
rec = KaldiRecognizer(model, wf.getframerate())

while True:
    data = wf.readframes(4000)
    if len(data) == 0:
        break
    if rec.AcceptWaveform(data):
        result = json.loads(rec.Result())
        print(result['text'])
```

## 4. Практическая реализация для Personal Assistant

### 4.1 Структура модуля голосового интерфейса

```
src/
├── integrations/
│   ├── voice/
│   │   ├── __init__.py
│   │   ├── termux_api.py      # Termux-API обертки
│   │   ├── gemini_voice.py    # Gemini интеграция
│   │   └── voice_assistant.py # Главный модуль
```

### 4.2 Модуль Termux API (termux_api.py)

```python
"""Termux API интеграция для голосового ввода/вывода"""
import subprocess
import json
from typing import Optional

class TermuxAPI:
    """Обертка для Termux-API команд"""
    
    @staticmethod
    def is_available() -> bool:
        """Проверка доступности Termux-API"""
        try:
            subprocess.run(['termux-speech-to-text', '-h'], 
                         capture_output=True, timeout=1)
            return True
        except:
            return False
    
    @staticmethod
    def speech_to_text(language: str = 'ru-RU') -> Optional[str]:
        """Распознавание речи"""
        try:
            result = subprocess.run(
                ['termux-speech-to-text'],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                return result.stdout.strip()
            return None
        except subprocess.TimeoutExpired:
            print("Таймаут распознавания речи")
            return None
        except Exception as e:
            print(f"Ошибка STT: {e}")
            return None
    
    @staticmethod
    def text_to_speech(text: str, language: str = 'ru-RU') -> bool:
        """Озвучивание текста"""
        try:
            subprocess.run(
                ['termux-tts-speak', '-l', language, text],
                check=True,
                timeout=10
            )
            return True
        except Exception as e:
            print(f"Ошибка TTS: {e}")
            return False
    
    @staticmethod
    def get_tts_engines() -> list:
        """Получить список TTS движков"""
        try:
            result = subpr
