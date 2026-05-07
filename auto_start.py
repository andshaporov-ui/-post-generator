import subprocess
import time
import os
import signal

def is_server_running():
    """Проверка, запущен ли уже сервер"""
    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 3000))
        sock.close()
        return result == 0
    except:
        return False

def start_server():
    """Запуск сервера"""
    if is_server_running():
        print("Сервер уже запущен!")
        return
    
    print("Запуск сервера...")
    os.chdir("C:\\Users\\andrej\\OneDrive\\Документы\\dag")
    subprocess.Popen(["python", "app.py"], 
                   stdout=subprocess.PIPE, 
                   stderr=subprocess.PIPE)
    time.sleep(3)
    
    if is_server_running():
        print("Сервер успешно запущен на http://127.0.0.1:3000")
    else:
        print("Ошибка запуска сервера")

if __name__ == "__main__":
    start_server()
