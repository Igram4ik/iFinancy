import tkinter as tk
from tkinter import ttk
from transactions import TransactionFrame
from statistics import StatisticsFrame

class Dashboard(tk.Toplevel):
    def __init__(self, master, user_id):
        super().__init__(master)
        self.user_id = user_id
        self.title("Панель управления финансами")
        self.geometry("800x600")
        self.create_widgets()

    def create_widgets(self):
        notebook = ttk.Notebook(self)
        transactions_frame = TransactionFrame(notebook, self.user_id)
        stats_frame = StatisticsFrame(notebook, self.user_id)
        notebook.add(transactions_frame, text="Транзакции")
        notebook.add(stats_frame, text="Статистика")
        notebook.pack(expand=True, fill='both')

        # Строка состояния или информация о пользователе
        db = Database().get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT full_name FROM users WHERE id=%s", (self.user_id,))
        user = cursor.fetchone()
        cursor.close()
        if user:
            ttk.Label(self, text=f"Пользователь: {user['full_name']}", anchor='w').pack(side='bottom', fill='x', padx=5, pady=2)