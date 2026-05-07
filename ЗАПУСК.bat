@echo off
title Генератор постов
echo Проверка запуска сервера...

REM Проверяем, занят ли порт 3000
netstat -ano | find "0.0.0.0:3000" >nul
if %errorlevel%==0 (
    echo Сервер уже запущен!
    goto :show_info
)

echo Запуск сервера...
cd "C:\Users\andrej\OneDrive\Документы\dag"
start "" "C:\Users\andrej\AppData\Local\Programs\Python\Python314\python.exe" app.py

echo Ожидание запуска сервера...
timeout /t 3 >nul

:show_info
echo.
echo ========== ИНФОРМАЦИЯ ДЛЯ ПОДКЛЮЧЕНИЯ ==========
echo.
echo Сайт доступен по адресам:
echo 1. На этом компьютере: http://127.0.0.1:3000
echo 2. С Android смартфона: http://192.168.0.183:3000
echo    (подключитесь к той же Wi-Fi сети)
echo.
echo ========== ВАЖНО: Не закрывайте это окно! ==========
echo.
pause
