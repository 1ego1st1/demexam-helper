@echo off
echo === Установка ИИ-помощника (light) ===
echo.
echo [1/3] Python-библиотеки...
pip install -r requirements.txt
echo [2/3] Проверка Ollama...
ollama --version
if %errorlevel% neq 0 (
    echo ОШИБКА: Ollama не установлена! https://ollama.com
    pause
    exit /b 1
)
echo [3/3] Модель qwen2.5:0.5b (лёгкая)...
ollama list | findstr "qwen2.5:0.5b" >nul
if %errorlevel% neq 0 (
    echo Скачиваю модель (~400 МБ)...
    ollama pull qwen2.5:0.5b
)
echo.
echo === Готово! Запустите start.bat ===
pause