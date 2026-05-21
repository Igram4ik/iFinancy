import tkinter as tk
from tkinter import ttk, messagebox
import bcrypt
from database import Database

class AuthWindow(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.on_success = on_success
        self.title("Вход / Регистрация")
        self.geometry("400x350")
        self.resizable(False, False)
        self.create_widgets()
        self.protocol("WM_DELETE_WINDOW", master.destroy)  # Закрыть всё при выходе

    def create_widgets(self):
        notebook = ttk.Notebook(self)
        login_frame = ttk.Frame(notebook)
        register_frame = ttk.Frame(notebook)
        notebook.add(login_frame, text="Вход")
        notebook.add(register_frame, text="Регистрация")
        notebook.pack(expand=True, fill='both', padx=10, pady=10)

        # --- Вход ---
        ttk.Label(login_frame, text="Email:").pack(pady=5)
        self.login_email = ttk.Entry(login_frame, width=30)
        self.login_email.pack(pady=5)
        ttk.Label(login_frame, text="Пароль:").pack(pady=5)
        self.login_password = ttk.Entry(login_frame, show='*', width=30)
        self.login_password.pack(pady=5)
        ttk.Button(login_frame, text="Войти", command=self.login).pack(pady=20)

        # --- Регистрация ---
        ttk.Label(register_frame, text="ФИО:").pack(pady=5)
        self.reg_fullname = ttk.Entry(register_frame, width=30)
        self.reg_fullname.pack(pady=5)
        ttk.Label(register_frame, text="Email:").pack(pady=5)
        self.reg_email = ttk.Entry(register_frame, width=30)
        self.reg_email.pack(pady=5)
        ttk.Label(register_frame, text="Пароль:").pack(pady=5)
        self.reg_password = ttk.Entry(register_frame, show='*', width=30)
        self.reg_password.pack(pady=5)
        ttk.Button(register_frame, text="Зарегистрироваться", command=self.register).pack(pady=20)

    def login(self):
        email = self.login_email.get().strip()
        password = self.login_password.get()
        db = Database().get_connection()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, password_hash FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        if user and bcrypt.checkpw(password.encode(), user['password_hash'].encode()):
            self.destroy()
            self.on_success(user['id'])
        else:
            messagebox.showerror("Ошибка", "Неверный email или пароль")
        cursor.close()

    def register(self):
        fullname = self.reg_fullname.get().strip()
        email = self.reg_email.get().strip()
        password = self.reg_password.get()
        if not fullname or not email or not password:
            messagebox.showwarning("Заполните все поля")
            return
        if len(password) < 6:
            messagebox.showwarning("Пароль должен быть не менее 6 символов")
            return

        db = Database().get_connection()
        cursor = db.cursor()
        try:
            hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
            cursor.execute(
                "INSERT INTO users (full_name, email, password_hash) VALUES (%s, %s, %s)",
                (fullname, email, hashed.decode())
            )
            db.commit()
            messagebox.showinfo("Успех", "Регистрация прошла успешно. Теперь войдите.")
            # Очистка полей
            self.reg_fullname.delete(0, 'end')
            self.reg_email.delete(0, 'end')
            self.reg_password.delete(0, 'end')
        except mysql.connector.IntegrityError:
            messagebox.showerror("Ошибка", "Пользователь с таким email уже существует")
        finally:
            cursor.close()