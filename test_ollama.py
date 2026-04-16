#!/usr/bin/env python3
"""
Скрипт для проверки установки и настройки Ollama
"""
import subprocess
import sys
import os
from pathlib import Path

def check_if_ollama_installed():
    """Проверить, установлен ли Ollama"""
    try:
        result = subprocess.run(['ollama', '--version'], 
                              capture_output=True, 
                              text=True,
                              timeout=10)
        return result.returncode == 0
    except FileNotFoundError:
        return False
    except subprocess.TimeoutExpired:
        return False

def check_if_ollama_running():
    """Проверить, запущен ли Ollama"""
    import requests
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        return response.status_code == 200
    except:
        return False

def get_available_models():
    """Получить список установленных моделей"""
    import requests
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        if response.status_code == 200:
            data = response.json()
            return [model['name'] for model in data.get('models', [])]
        return []
    except:
        return []

def install_ollama_on_windows():
    """Инструкции для установки Ollama на Windows"""
    print("Для установки Ollama на Windows:")
    print("1. Перейдите на https://ollama.ai/download")
    print("2. Скачайте и запустите установщик для Windows")
    print("3. Запустите Ollama (он должен появиться в системном трее)")
    print("4. После установки перезапустите этот скрипт")
    return False

def main():
    print("=== Тестирование Ollama ===\n")
    
    # Проверка установки
    print("1. Проверка установки Ollama...")
    if check_if_ollama_installed():
        print("   [+] Ollama установлен")
    else:
        print("   [-] Ollama не установлен")
        if sys.platform.startswith('win'):
            install_ollama_on_windows()
        return False
    
    # Проверка запуска
    print("\n2. Проверка запуска Ollama...")
    if check_if_ollama_running():
        print("   [+] Ollama запущен и работает")
    else:
        print("   [-] Ollama не запущен")
        print("      Запустите 'ollama serve' в отдельной консоли")
        return False
    
    # Проверка моделей
    print("\n3. Проверка наличия моделей...")
    models = get_available_models()
    if models:
        print(f"   [+] Найдено моделей: {len(models)}")
        for model in models:
            print(f"      - {model}")
    else:
        print("   [-] Нет установленных моделей")
        print("      Установите модель, например:")
        print("      ollama pull gemma:2b")
        print("      или")
        print("      ollama pull llama2:7b")
    
    # Тестовый запрос
    print("\n4. Тестовый запрос к Ollama...")
    try:
        import ollama
        # Попробуем самую первую модель из списка или gemma:2b
        test_model = "gemma:2b"  # по умолчанию
        if models:
            test_model = models[0]  # берем первую доступную
        
        print(f"   Попытка подключения к модели: {test_model}")
        
        response = ollama.chat(
            model=test_model,
            messages=[
                {'role': 'user', 'content': 'Привет! Ответь только словом "Привет".'}
            ]
        )
        
        print(f"   [+] Ответ получен: {response['message']['content'][:50]}...")
        
    except ImportError:
        print("   [-] Модуль ollama не установлен")
        print("      Установите: pip install ollama")
    except Exception as e:
        print(f"   [-] Ошибка при тестовом запросе: {e}")
    
    print("\n=== Результаты тестирования ===")
    print(f"Ollama установлен: {'Да' if check_if_ollama_installed() else 'Нет'}")
    print(f"Ollama запущен: {'Да' if check_if_ollama_running() else 'Нет'}")
    print(f"Модели доступны: {'Да' if models else 'Нет'}")
    
    if check_if_ollama_installed() and check_if_ollama_running() and models:
        print("\n[*] Ollama полностью готов к работе!")
        print("Теперь вы можете использовать AI команды:")
        print("python -m src ai test")
        print("python -m src ai chat -i")
        return True
    else:
        print("\n[!] Ollama требует настройки")
        return False

if __name__ == "__main__":
    main()