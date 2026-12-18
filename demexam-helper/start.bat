@echo off
echo === Запуск ИИ-помощника ===
echo.
echo Запускаю Ollama-сервер...
start "Ollama Server" cmd /c "ollama serve"
timeout /t 3 /nobreak >nul
echo Запускаю веб-интерфейс...
start "RAG Bot" cmd /c "python rag_bot.py"
timeout /t 5 /nobreak >nul
echo Открываю браузер...
start http://localhost:8080
echo.
echo === Помощник запущен! ===
echo Не закрывайте окна консоли!
pause