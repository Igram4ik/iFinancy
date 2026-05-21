import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import Database

class TransactionFrame(ttk.Frame):
    def __init__(self, master, user_id):
        super().__init__(master)
        self.user_id = user_id
        self.create_widgets()
        self.load_transactions()

    def create_widgets(self):
        # --- Форма добавления ---
        add_frame = ttk.LabelFrame(self, text="Новая транзакция", padding=10)
        add_frame.pack(fill='x', padx=10, pady=5)

        ttk.Label(add_frame, text="Сумма:").grid(row=0, column=0, sticky='w')
        self.amount_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.amount_var, width=15).grid(row=0, column=1, padx=5)

        ttk.Label(add_frame, text="Тип:").grid(row=0, column=2, sticky='w')
        self.type_var = tk.StringVar(value='expense')
        ttk.Combobox(add_frame, textvariable=self.type_var, values=['income', 'expense'],
                     state='readonly', width=10).grid(row=0, column=3, padx=5)

        ttk.Label(add_frame, text="Описание:").grid(row=1, column=0, sticky='w', pady=5)
        self.desc_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.desc_var, width=40).grid(row=1, column=1, columnspan=3,
                                                                        sticky='ew', padx=5)
        ttk.Label(add_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=2, column=0, sticky='w')
        self.date_var = tk.StringVar(value=date.today().isoformat())
        ttk.Entry(add_frame, textvariable=self.date_var, width=15).grid(row=2, column=1, padx=5)

        ttk.Button(add_frame, text="Добавить", command=self.add_transaction).grid(row=2, column=2, columnspan=2, pady=10)

        # --- Список транзакций ---
        list_frame = ttk.LabelFrame(self, text="История операций", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=5)

        columns = ('id', 'date', 'type', 'amount', 'description')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        self.tree.heading('id', text='ID')
        self.tree.heading('date', text='Дата')
        self.tree.heading('type', text='Тип')
        self.tree.heading('amount', text='Сумма')
        self.tree.heading('description', text='Описание')
        self.tree.column('id', width=40, anchor='center')
        self.tree.column('date', width=100)
        self.tree.column('type', width=80)
        self.tree.column('amount', width=100)
        self.tree.column('description', width=200)

        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        ttk.Button(list_frame, text="Удалить выбранную", command=self.delete_transaction).pack(pady=5)

    def add_transaction(self):
        try:
            amount = float(self.amount_var.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректная сумма")
            return
        type_ = self.type_var.get()
        desc = self.desc_var.get()
        date_str = self.date_var.get()
        db = Database().get_connection()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO transactions (user_id, amount, type, description, date) VALUES (%s, %s, %s, %s, %s)",
            (self.user_id, amount, type_, desc, date_str)
        )
        db.commit()
        cursor.close()
        # Очистка полей
        self.amount_var.set('')
        self.desc_var.set('')
        self.date_var.set(date.today().isoformat())
        self.load_transactions()

    def load_transactions(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        db = Database().get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, date, type, amount, description FROM transactions WHERE user_id=%s ORDER BY date DESC, id DESC",
            (self.user_id,)
        )
        for row in cursor:
            self.tree.insert('', 'end', values=(row['id'], row['date'], row['type'], row['amount'], row['description']))
        cursor.close()

    def delete_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Не выбрана транзакция")
            return
        trans_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Подтверждение", "Удалить транзакцию?"):
            db = Database().get_connection()
            cursor = db.cursor()
            cursor.execute("DELETE FROM transactions WHERE id=%s AND user_id=%s", (trans_id, self.user_id))
            db.commit()
            cursor.close()
            self.load_transactions()