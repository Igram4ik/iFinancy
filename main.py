import tkinter as tk
from tkinter import messagebox
import threading
import queue

from database import check_connection, Database
from auth import AuthWindow
from dashboard import Dashboard
from splash import SplashScreen
from styles import apply_styles

def main():
    root = tk.Tk()
    root.withdraw()  # Скрываем главное окно до поры

    apply_styles()

    # Показываем заставку
    splash = SplashScreen(root)
    result_queue = queue.Queue()

    def check_db_in_thread():
        """Фоновая проверка подключения к БД."""
        ok, msg = check_connection()
        result_queue.put((ok, msg))

    # Запускаем проверку в отдельном потоке
    threading.Thread(target=check_db_in_thread, daemon=True).start()

    def poll_result():
        """Периодически проверяет очередь на результат проверки БД."""
        try:
            ok, msg = result_queue.get_nowait()
        except queue.Empty:
            # Результат ещё не готов – проверяем снова через 100 мс
            root.after(100, poll_result)
            return

        # Результат получен – закрываем заставку
        splash.destroy()

        if not ok:
            messagebox.showerror("Ошибка подключения",
                                 f"Не удалось подключиться к базе данных.\n\n{msg}")
            root.destroy()
            return

        # Подключение успешно – инициализируем синглтон БД
        try:
            Database()  # Создаст соединение и таблицы
        except Exception as e:
            messagebox.showerror("Ошибка БД", str(e))
            root.destroy()
            return

        # Открываем окно авторизации
        def on_login_success(user_id):
            dashboard = Dashboard(root, user_id)
            dashboard.protocol("WM_DELETE_WINDOW", root.destroy)

        auth_window = AuthWindow(root, on_login_success)

    root.after(100, poll_result)
    root.mainloop()

if __name__ == "__main__":
    main()