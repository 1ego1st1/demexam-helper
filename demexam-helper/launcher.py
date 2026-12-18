import subprocess
import time
import webbrowser
import os
import sys
import ctypes

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def resource_path(relative_path):
    """Путь к файлам рядом с exe"""
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative_path)

def main():
    os.chdir(resource_path("."))
    
    print("🚀 Запуск ИИ-помощника...")
    
    # 1. Запускаем Ollama (если не запущена)
    try:
        subprocess.Popen(["ollama", "serve"], 
                        creationflags=subprocess.CREATE_NO_WINDOW,
                        stdout=subprocess.DEVNULL, 
                        stderr=subprocess.DEVNULL)
        print("✅ Ollama запущена")
    except Exception as e:
        print(f"❌ Ollama не найдена! Установи с https://ollama.com")
        input("Нажми Enter для выхода...")
        return
    
    time.sleep(3)
    
    # 2. Запускаем Flask-сервер
    subprocess.Popen(["python", "rag_bot.py"],
                    creationflags=subprocess.CREATE_NO_WINDOW)
    print("✅ Сервер запущен")
    
    time.sleep(5)
    
    # 3. Открываем браузер
    webbrowser.open("http://localhost:8080")
    
    print("\n🎉 Помощник работает!")
    print("Не закрывай это окно!")
    input("Нажми Enter для остановки...")

if __name__ == "__main__":
    main()
