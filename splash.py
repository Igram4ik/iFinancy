import tkinter as tk
from tkinter import ttk

class SplashScreen(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.overrideredirect(True)  # Убираем системную рамку
        self.configure(background='#2c3e50')

        # Размеры и позиция по центру экрана
        width, height = 320, 120
        x = master.winfo_screenwidth() // 2 - width // 2
        y = master.winfo_screenheight() // 2 - height // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

        # Метка с текстом
        label = tk.Label(
            self,
            text="Подключение к базе данных...",
            font=('Segoe UI', 11, 'bold'),
            fg='white',
            bg='#2c3e50'
        )
        label.pack(pady=(25, 10))

        # Индикатор прогресса (неопределённый режим)
        self.progress = ttk.Progressbar(self, mode='indeterminate', length=250)
        self.progress.pack(pady=5)
        self.progress.start(15)  # Скорость анимации