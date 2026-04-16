# Personal Assistant CLI

Личный ассистент для управления задачами, календарем и заметками с поддержкой AI (Gemma 2B).

## Возможности

- 📋 **Задачи** - управление задачами с дедлайнами
- 🎯 **Гибкие задачи** - задачи без строгих сроков с приоритетами
- 📅 **Календарь** - управление событиями
- 📝 **Заметки** - создание и организация заметок с тегами
- ⏰ **Напоминания** - настройка напоминаний
- 🤖 **AI помощник (Gemma 2B)** - интеллектуальные рекомендации и анализ загруженности

## Быстрый старт

### Установка

```bash
# 1. Установите зависимости
pip install -r requirements.txt

# 2. Инициализируйте приложение
python -m src init

# 3. (Опционально) Установите Ollama + Gemma для AI функций
python setup_ollama.py
```

📖 **Подробная инструкция по AI:** [QUICKSTART_GEMMA.md](QUICKSTART_GEMMA.md)

### Управление задачами

```bash
# Добавить задачу
python -m src.main task add "Купить продукты" --deadline "2026-04-20 18:00"

# Список задач
python -m src.main task list

# Начать работу над задачей
python -m src.main task start 1

# Отметить задачу как выполненную
python -m src.main task done 1

# Удалить задачу
python -m src.main task delete 1
```

### Гибкие задачи (без строгих дедлайнов)

```bash
# Добавить гибкую задачу
python -m src.main flex add "Прочитать книгу" \
  --priority urgent \
  --window this_week \
  --desc "Книга по Python" \
  --context "Нужно для проекта"

# Список гибких задач
python -m src.main flex list

# Фильтр по приоритету
python -m src.main flex list --priority urgent

# Изменить приоритет
python -m src.main flex priority 1 soon

# Отметить как выполненную
python -m src.main flex done 1
```

**Приоритеты:** `urgent`, `soon`, `someday`  
**Временные окна:** `this_week`, `this_month`, `this_quarter`, `no_deadline`

### События календаря

```bash
# Добавить событие
python -m src.main event add "Встреча с командой" \
  --start "2026-04-16 10:00" \
  --end "2026-04-16 11:00" \
  --location "Офис" \
  --desc "Обсуждение проекта"

# Список событий
python -m src.main event list

# События за период
python -m src.main event list --start "2026-04-15" --end "2026-04-20"

# Удалить событие
python -m src.main event delete 1
```

### Заметки

```bash
# Добавить заметку
python -m src.main note add "Идея для проекта" \
  --content "Реализовать функцию экспорта данных" \
  --tags "идеи,проект"

# Список заметок
python -m src.main note list

# Поиск по тексту
python -m src.main note list --search "проект"

# Фильтр по тегам
python -m src.main note list --tags "идеи"

# Показать полное содержание
python -m src.main note show 1

# Редактировать заметку
python -m src.main note edit 1 --content "Новое содержание"

# Удалить заметку
python -m src.main note delete 1
```

### Напоминания

```bash
# Добавить напоминание (относительное время)
python -m src.main remind add "Позвонить клиенту" --when 2h
python -m src.main remind add "Отправить отчет" --when 30m
python -m src.main remind add "Встреча" --when 1d

# Добавить напоминание (точное время)
python -m src.main remind add "Важная встреча" \
  --when "2026-04-16 09:00" \
  --desc "Подготовить презентацию"

# Список напоминаний
python -m src.main remind list

# Проверить просроченные напоминания
python -m src.main remind check

# Удалить напоминание
python -m src.main remind delete 1
```

**Форматы времени:**
- Относительное: `30m` (минуты), `2h` (часы), `1d` (дни), `1w` (недели)
- Абсолютное: `YYYY-MM-DD HH:MM` (например, `2026-04-20 15:30`)

### AI помощник

> **Требуется:** Установленный [Ollama](https://ollama.ai) с моделью (рекомендуется `gemma:2b`)

```bash
# Проверить подключение к Ollama
python -m src ai test

# Показать доступные модели
python -m src ai models

# Интерактивный чат с AI
python -m src ai chat --interactive

# Чат с потоковым выводом (для длинных ответов)
python -m src ai chat --interactive --stream

# Одиночный вопрос
python -m src ai chat "Как лучше организовать мои задачи?"

# Попросить AI предложить время для гибкой задачи
python -m src ai suggest 1

# Анализ текущей загруженности
python -m src ai analyze
```

## Конфигурация

Создайте файл `.env` в корне проекта для настройки:

```env
# AI Settings
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=gemma:2b
OLLAMA_TEMPERATURE=0.7
OLLAMA_MAX_TOKENS=512

# Google Calendar (опционально)
GOOGLE_CALENDAR_ENABLED=false
GOOGLE_CREDENTIALS_PATH=/path/to/credentials.json

# Telegram (опционально)
TELEGRAM_ENABLED=false
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Reminders
REMINDER_CHECK_INTERVAL=60
```

## Установка как CLI команды

Для использования команды `assistant` вместо `python -m src.main`:

```bash
pip install -e .
```

После этого можно использовать:

```bash
assistant init
assistant task add "Моя задача"
assistant ai chat --interactive
```

## Интеграции

### Google Calendar

1. Создайте проект в [Google Cloud Console](https://console.cloud.google.com)
2. Включите Google Calendar API
3. Создайте OAuth 2.0 credentials
4. Скачайте `credentials.json`
5. Укажите путь в `.env`:
   ```env
   GOOGLE_CALENDAR_ENABLED=true
   GOOGLE_CREDENTIALS_PATH=/path/to/credentials.json
   ```

### Telegram Bot

1. Создайте бота через [@BotFather](https://t.me/botfather)
2. Получите токен бота
3. Получите ваш chat_id (можно через [@userinfobot](https://t.me/userinfobot))
4. Настройте в `.env`:
   ```env
   TELEGRAM_ENABLED=true
   TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
   TELEGRAM_CHAT_ID=123456789
   ```

### Ollama (AI)

1. Установите [Ollama](https://ollama.ai)
2. Скачайте модель Gemma 2B:
   ```bash
   ollama pull gemma:2b
   ```
3. Запустите Ollama:
   ```bash
   ollama serve
   ```
4. Проверьте подключение:
   ```bash
   python -m src ai test
   ```

**Доступные модели:**
- `gemma:2b` - Быстрая, 2.7GB (рекомендуется)
- `gemma:7b` - Более качественная, 5.2GB
- `llama2:7b` - Meta Llama 2
- `mistral:7b` - Mistral AI
- `phi:2.7b` - Microsoft Phi (маленькая и быстрая)

Подробнее см. [OLLAMA_INTEGRATION.md](OLLAMA_INTEGRATION.md)

## Структура проекта

```
personal-assistant/
├── src/
│   ├── ai/              # AI помощник
│   ├── database/        # Модели и подключение к БД
│   ├── integrations/    # Google Calendar, Telegram
│   ├── modules/         # Основные модули (tasks, notes, etc.)
│   ├── utils/           # Утилиты и конфигурация
│   └── main.py          # Точка входа
├── requirements.txt     # Зависимости
├── setup.py            # Установка пакета
└── README.md           # Документация
```

## Примеры использования

### Типичный рабочий день

```bash
# Утро - проверить задачи на сегодня
assistant task list

# Добавить новую задачу
assistant task add "Написать отчет" --deadline "2026-04-15 17:00"

# Начать работу
assistant task start 1

# Добавить заметку с идеей
assistant note add "Идея улучшения" --content "..." --tags "работа"

# Установить напоминание
assistant remind add "Обед" --when 2h

# Вечер - завершить задачу
assistant task done 1

# Спросить AI о планировании
assistant ai chat "Что мне сделать завтра?"
```

### Планирование недели

```bash
# Добавить гибкие задачи на неделю
assistant flex add "Изучить новую библиотеку" \
  --priority soon --window this_week

assistant flex add "Рефакторинг кода" \
  --priority someday --window this_month

# Попросить AI проанализировать загруженность
assistant ai analyze

# Получить рекомендации по времени выполнения
assistant ai suggest 1
```

## Требования

- Python 3.8+
- SQLite (встроен в Python)
- Ollama (опционально, для AI функций)

## Лицензия

MIT

## Автор

Your Name <your.email@example.com>

## Поддержка

Если у вас возникли вопросы или проблемы, создайте issue в репозитории.
