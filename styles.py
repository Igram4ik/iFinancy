from tkinter import ttk, font

def apply_styles():
    style = ttk.Style()
    style.theme_use('clam')

    # Цветовая палитра
    BG = '#f0f0f5'
    FG = '#2c3e50'
    ACCENT = '#3498db'
    style.configure('.', background=BG, foreground=FG, font=('Segoe UI', 10))
    style.configure('TLabel', background=BG)
    style.configure('TFrame', background=BG)
    style.configure('TNotebook', background=BG, borderwidth=0)
    style.configure('TNotebook.Tab', padding=[15, 5], font=('Segoe UI', 10, 'bold'))
    style.map('TNotebook.Tab', background=[('selected', ACCENT), ('!selected', BG)],
              foreground=[('selected', 'white'), ('!selected', FG)])
    style.configure('TButton', background=ACCENT, foreground='white', borderwidth=0, padding=8)
    style.map('TButton', background=[('active', '#2980b9')])
    style.configure('TEntry', fieldbackground='white', borderwidth=1, relief='solid')
    style.configure('TCombobox', fieldbackground='white')
    style.configure('Treeview', background='white', fieldbackground='white', foreground=FG)
    style.configure('Treeview.Heading', background=ACCENT, foreground='white', font=('Segoe UI', 9, 'bold'))
    style.map('Treeview.Heading', background=[('active', '#2980b9')])
    style.configure('TLabelframe', background=BG, borderwidth=1, relief='solid')
    style.configure('TLabelframe.Label', background=BG, foreground=FG, font=('Segoe UI', 11, 'bold'))