import tkinter as tk
from tkinter import ttk
from datetime import datetime
from database import Database
from calendar import month_name

class StatisticsFrame(ttk.Frame):
    def __init__(self, master, user_id):
        super().__init__(master)
        self.user_id = user_id
        self.create_widgets()

    def create_widgets(self):
        control_frame = ttk.Frame(self)
        control_frame.pack(pady=10)

        ttk.Label(control_frame, text="Месяц:").pack(side='left')
        self.month_var = tk.StringVar()
        months = [f"{i:02d}" for i in range(1, 13)]
        self.month_combo = ttk.Combobox(control_frame, textvariable=self.month_var,
                                        values=months, state='readonly', width=5)
        self.month_combo.pack(side='left', padx=5)
        self.month_combo.set(f"{datetime.now().month:02d}")

        ttk.Label(control_frame, text="Год:").pack(side='left', padx=(10,0))
        self.year_var = tk.StringVar(value=str(datetime.now().year))
        ttk.Entry(control_frame, textvariable=self.year_var, width=6).pack(side='left', padx=5)

        ttk.Button(control_frame, text="Показать", command=self.show_stats).pack(side='left', padx=10)

        self.result_frame = ttk.LabelFrame(self, text="Статистика", padding=15)
        self.result_frame.pack(fill='both', expand=True, padx=20, pady=10)

        self.income_label = ttk.Label(self.result_frame, text="Доход: ", font=('', 12))
        self.income_label.pack(anchor='w', pady=5)
        self.expense_label = ttk.Label(self.result_frame, text="Расход: ", font=('', 12))
        self.expense_label.pack(anchor='w', pady=5)
        self.budget_label = ttk.Label(self.result_frame, text="Бюджет (остаток): ", font=('', 12, 'bold'))
        self.budget_label.pack(anchor='w', pady=10)

    def show_stats(self):
        month = self.month_var.get()
        year = self.year_var.get()
        if not month or not year:
            return
        try:
            year = int(year)
        except ValueError:
            return
        period_start = f"{year}-{month}-01"
        # Определяем последний день месяца
        import calendar
        last_day = calendar.monthrange(year, int(month))[1]
        period_end = f"{year}-{month}-{last_day}"

        db = Database().get_connection()
        cursor = db.cursor()
        cursor.execute("""
            SELECT 
                COALESCE(SUM(CASE WHEN type='income' THEN amount ELSE 0 END), 0) AS income,
                COALESCE(SUM(CASE WHEN type='expense' THEN amount ELSE 0 END), 0) AS expense
            FROM transactions
            WHERE user_id=%s AND date BETWEEN %s AND %s
        """, (self.user_id, period_start, period_end))
        income, expense = cursor.fetchone()
        cursor.close()

        budget = income - expense
        self.income_label.config(text=f"Доход: {income:.2f} руб.")
        self.expense_label.config(text=f"Расход: {expense:.2f} руб.")
        self.budget_label.config(text=f"Бюджет (остаток): {budget:.2f} руб.")