import mysql.connector
from mysql.connector import Error
import winreg  # Для работы с реестром Windows
import socket  # Для создания сокетов, если понадобится
import socks  # Для поддержки SOCKS5 прокси (необходимо установить PySocks)

# Конфигурация подключения к БД
DB_CONFIG = {
    'host': '146.158.116.134',
    'port': '3838',
    'database': 'ifinancy',
    'user': 'ifinancy',
    'password': 'asdfghjkl123'
}


def get_windows_proxy_settings():
    """
    Проверяет настройки прокси в реестре Windows.
    Возвращает кортеж (is_enabled, proxy_address).
    """
    try:
        with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
        ) as key:
            proxy_enable, _ = winreg.QueryValueEx(key, "ProxyEnable")
            if proxy_enable:
                proxy_server, _ = winreg.QueryValueEx(key, "ProxyServer")
                return True, proxy_server
            else:
                return False, None
    except FileNotFoundError:
        # Ключ реестра не найден, прокси не настроен
        return False, None
    except Exception as e:
        print(f"Не удалось прочитать настройки прокси: {e}")
        # В случае ошибки считаем, что прокси нет
        return False, None


def apply_proxy_settings():
    """
    Проверяет системные настройки и, если нужно, настраивает SOCKS прокси.
    Возвращает True, если прокси был применен.
    """
    is_enabled, proxy_address = get_windows_proxy_settings()
    if is_enabled and proxy_address:
        try:
            # Разбираем адрес прокси (формат "host:port")
            proxy_host, proxy_port_str = proxy_address.split(":")
            proxy_port = int(proxy_port_str)

            # Устанавливаем SOCKS5 прокси для всех исходящих соединений
            socks.set_default_proxy(socks.SOCKS5, proxy_host, proxy_port)
            socket.socket = socks.socksocket
            print(f"Подключение через SOCKS5 прокси: {proxy_host}:{proxy_port}")
            return True
        except Exception as e:
            print(f"Не удалось применить настройки прокси: {e}")
            # Если настройка не удалась, не используем прокси
            return False
    else:
        # Прокси выключен или не настроен
        print("Подключение напрямую (без прокси)")
        return False


def check_connection():
    """
    Проверяет возможность подключения к БД.
    Возвращает (True, "") при успехе, иначе (False, "текст ошибки").
    """
    # Применяем системные настройки прокси перед проверкой
    apply_proxy_settings()

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            conn.close()
            return True, ""
    except Error as e:
        return False, str(e)
    return False, "Неизвестная ошибка подключения"


class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            # Применяем настройки прокси при первом создании экземпляра
            apply_proxy_settings()
            cls._instance._init_connection()
        return cls._instance

    # ... (остальные методы класса Database остаются без изменений)