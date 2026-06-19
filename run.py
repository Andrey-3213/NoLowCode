import tkinter as tk
from auth import LoginWindow
from main_app import SimpleProjectManager
import sys
import os


def start_main_app(user_id, role, name):
    """Запуск основного приложения"""
    root = tk.Tk()
    app = SimpleProjectManager(root, user_id, role, name)
    root.mainloop()


def restart_app():
    """Перезапуск приложения"""
    python = sys.executable
    os.execl(python, python, *sys.argv)


if __name__ == "__main__":
    root = tk.Tk()
    login_win = LoginWindow(root, start_main_app)
    root.mainloop()