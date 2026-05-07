@echo off
title Генератор постов
echo Запуск сервера...
cd "C:\Users\andrej\OneDrive\Документы\dag"
start "" "C:\Users\andrej\AppData\Local\Programs\Python\Python314\python.exe" app.py
timeout /t 3 >nul
echo Сервер запущен! Откройте http://127.0.0.1:3000
start http://127.0.0.1:3000
pause
