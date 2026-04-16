# Интеграция Ollama с Gemma 2B в Python приложение

## Установка Ollama

### Windows
1. Скачайте Ollama с официального сайта: https://ollama.ai/download
2. Установите и запустите Ollama
3. Ollama автоматически запустится как сервис на `http://localhost:11434`

### Linux
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### macOS
```bash
brew install ollama
```

## Установка модели Gemma 2B

После установки Ollama выполните:

```bash
# Скачать и установить Gemma 2B (2.7GB)
ollama pull gemma:2b

# Или Gemma 7B для лучшего качества (5.2GB)
ollama pull gemma:7b

# Проверить установленные модели
ollama list
```

## Использование в вашем приложении

### 1. Обновите .env файл

```env
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=gemma:2b
```

### 2. Использование через CLI

```bash
# Интерактивный чат с AI
python -m src ai chat --interactive

# Одиночный вопрос
python -m src ai chat "Как лучше организовать мои задачи на неделю?"

# Получить рекомендацию для гибкой задачи
python -m src ai suggest 1

# Анализ загруженности
python -m src ai analyze
```

### 3. Использование в Python коде

```python
from src.ai.assistant import AIAssistant

# Создать AI ассистента
assistant = AIAssistant(model="gemma:2b")

# Простой чат
response = assistant.chat("Привет! Как дела?")
print(response)

# Чат с контекстом
context = {
    "tasks": [...],  # список задач
    "events": [...]  # список событий
}
response = assistant.chat("Что мне делать сегодня?", context=context)
print(response)
```

## Примеры использования

### Пример 1: Анализ задач

```bash
# Добавить несколько задач
python -m src task add "Написать отчет" --deadline "2026-04-16 18:00"
python -m src task add "Подготовить презентацию" --deadline "2026-04-17 15:00"
python -m src flex add "Изучить новую технологию" --priority soon --window this_week

# Попросить AI проанализировать
python -m src ai analyze
```

### Пример 2: Рекомендации по времени

```bash
# Создать гибкую задачу
python -m src flex add "Рефакторинг кода" \
  --priority urgent \
  --window this_week \
  --context "Нужно улучшить производительность модуля обработки данных"

# Получить рекомендацию от AI
python -m src ai suggest 1
```

### Пример 3: Интерактивный чат

```bash
python -m src ai chat --interactive

# В интерактивном режиме:
> Какие у меня задачи на сегодня?
> Когда лучше сделать рефакторинг?
> Помоги спланировать неделю
> exit  # для выхода
```

## Программная интеграция

### Создание собственного AI помощника

```python
from src.ai.assistant import AIAssistant
from src.database.db import get_db
from src.database.models import Task, Event

# Инициализация
assistant = AIAssistant(model="gemma:2b")

# Получить данные из БД
db = get_db()
with db.session_scope() as session:
    tasks = session.query(Task).filter(Task.status != "done").all()
    events = session.query(Event).all()
    
    # Создать контекст
    context = {
        "tasks": [{"title": t.title, "deadline": str(t.deadline)} for t in tasks],
        "events": [{"title": e.title, "start": str(e.start_time)} for e in events]
    }
    
    # Задать вопрос
    response = assistant.chat(
        "Проанализируй мою загруженность и дай рекомендации",
        context=context
    )
    print(response)
```

### Стриминг ответов (для длинных ответов)

```python
import ollama

def stream_chat(message: str):
    """Получить ответ с потоковой передачей"""
    stream = ollama.chat(
        model='gemma:2b',
        messages=[{'role': 'user', 'content': message}],
        stream=True,
    )
    
    for chunk in stream:
        print(chunk['message']['content'], end='', flush=True)
```

## Доступные модели Gemma

- `gemma:2b` - 2.7GB, быстрая, подходит для большинства задач
- `gemma:7b` - 5.2GB, более качественные ответы
- `gemma:2b-instruct` - оптимизирована для инструкций
- `gemma:7b-instruct` - лучшая для сложных задач

## Настройка параметров генерации

```python
response = assistant.client.chat(
    model='gemma:2b',
    messages=[
        {"role": "system", "content": "Ты помощник по планированию"},
        {"role": "user", "content": "Помоги спланировать день"}
    ],
    options={
        "temperature": 0.7,  # Креативность (0.0-1.0)
        "top_p": 0.9,        # Разнообразие ответов
        "top_k": 40,         # Количество вариантов
        "num_predict": 256,  # Максимальная длина ответа
    }
)
```

## Проверка работы Ollama

```bash
# Проверить, запущен ли Ollama
curl http://localhost:11434/api/tags

# Тестовый запрос
curl http://localhost:11434/api/generate -d '{
  "model": "gemma:2b",
  "prompt": "Привет! Как дела?",
  "stream": false
}'
```

## Устранение проблем

### Ollama не запускается
```bash
# Windows: Перезапустить службу
# Найти Ollama в трее и перезапустить

# Linux/Mac
ollama serve
```

### Модель не найдена
```bash
# Убедитесь, что модель скачана
ollama list

# Скачать заново
ollama pull gemma:2b
```

### Ошибка подключения
```python
# Проверить, что Ollama запущен
import requests
try:
    response = requests.get("http://localhost:11434/api/tags")
    print("Ollama работает:", response.status_code == 200)
except:
    print("Ollama не запущен")
```

## Преимущества локального AI

1. **Приватность** - данные не покидают ваш компьютер
2. **Бесплатно** - нет API ключей и лимитов
3. **Быстро** - нет задержек сети
4. **Офлайн** - работает без интернета
5. **Кастомизация** - можно настроить под свои нужды

## Системные требования

- **RAM**: минимум 8GB (рекомендуется 16GB)
- **Диск**: 3-6GB для модели
- **CPU**: любой современный процессор
- **GPU**: опционально, ускоряет работу (NVIDIA/AMD)

## Альтернативные модели

Если Gemma не подходит, попробуйте:

```bash
ollama pull llama2:7b        # Meta Llama 2
ollama pull mistral:7b       # Mistral AI
ollama pull codellama:7b     # Для программирования
ollama pull phi:2.7b         # Microsoft Phi (маленькая и быстрая)
```
