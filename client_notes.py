import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from models import DatabaseManager


class ClientNotesWindow:
    """Окно заметок о клиенте"""

    def __init__(self, parent, client_id, client_name):
        self.parent = parent
        self.client_id = client_id
        self.client_name = client_name
        self.db = DatabaseManager()

        self.window = tk.Toplevel(parent)
        self.window.title(f"Заметки о клиенте: {client_name}")
        self.window.geometry("700x500")

        self.setup_ui()
        self.load_notes()

    def setup_ui(self):
        """Настройка интерфейса"""
        # Заголовок
        header_frame = tk.Frame(self.window, bg='#2d3748', height=50)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)

        title_label = tk.Label(header_frame,
                               text=f"📝 Заметки о клиенте: {self.client_name}",
                               font=("Segoe UI", 12, "bold"),
                               bg='#2d3748',
                               fg='white')
        title_label.pack(pady=10)

        # Основной контейнер
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)

        # Верхняя часть - редактирование заметок
        edit_frame = tk.LabelFrame(main_frame, text="Редактировать заметки", padx=10, pady=10)
        edit_frame.pack(fill='x', pady=(0, 20))

        self.notes_text = scrolledtext.ScrolledText(edit_frame, height=8, width=80)
        self.notes_text.pack(fill='x')

        btn_frame = tk.Frame(edit_frame)
        btn_frame.pack(fill='x', pady=(10, 0))

        tk.Button(btn_frame,
                  text="💾 Сохранить заметки",
                  bg='#3182ce',
                  fg='white',
                  relief='flat',
                  command=self.save_notes).pack(side='left')

        tk.Button(btn_frame,
                  text="📋 Предпочтения дизайна",
                  bg='#805ad5',
                  fg='white',
                  relief='flat',
                  command=self.edit_preferences,
                  padx=10).pack(side='left', padx=(10, 0))

        # Нижняя часть - проекты клиента
        projects_frame = tk.LabelFrame(main_frame, text="Проекты клиента", padx=10, pady=10)
        projects_frame.pack(fill='both', expand=True)

        # Таблица проектов
        self.projects_tree = ttk.Treeview(projects_frame,
                                          columns=("project", "status", "progress", "actions"),
                                          show="headings",
                                          height=8)

        self.projects_tree.heading("project", text="Проект")
        self.projects_tree.heading("status", text="Статус")
        self.projects_tree.heading("progress", text="Прогресс")
        self.projects_tree.heading("actions", text="Действия")

        self.projects_tree.column("project", width=250)
        self.projects_tree.column("status", width=150)
        self.projects_tree.column("progress", width=100)
        self.projects_tree.column("actions", width=100)

        scrollbar = ttk.Scrollbar(projects_frame, orient="vertical", command=self.projects_tree.yview)
        self.projects_tree.configure(yscrollcommand=scrollbar.set)

        self.projects_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self.projects_tree.bind("<Double-1>", self.open_project_notes)

    def load_notes(self):
        """Загрузить заметки о клиенте"""
        client = self.db.get_client_by_id(self.client_id)
        if client:
            notes = client[3]  # notes field
            self.notes_text.delete("1.0", tk.END)
            self.notes_text.insert("1.0", notes)

            # Загружаем проекты
            self.load_projects()

    def load_projects(self):
        """Загрузить проекты клиента"""
        self.projects_tree.delete(*self.projects_tree.get_children())

        projects = self.db.get_client_projects(self.client_id)

        for project in projects:
            project_id, name, status, progress, requirements, design_notes, dev_notes = project

            progress_text = f"{progress}%" if progress else "0%"

            self.projects_tree.insert("", "end",
                                      values=(name, status, progress_text, "📝 Заметки"),
                                      tags=(str(project_id),))

    def save_notes(self):
        """Сохранить заметки о клиенте"""
        notes = self.notes_text.get("1.0", tk.END).strip()

        try:
            self.db.update_client(self.client_id, None, None, notes=notes)
            messagebox.showinfo("Успех", "Заметки сохранены!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить заметки: {e}")

    def edit_preferences(self):
        """Редактировать предпочтения дизайна"""
        pref_win = tk.Toplevel(self.window)
        pref_win.title("Предпочтения дизайна")
        pref_win.geometry("500x400")

        client = self.db.get_client_by_id(self.client_id)
        preferences = client[4] if client and len(client) > 4 else "{}"

        main_frame = tk.Frame(pref_win, padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)

        tk.Label(main_frame, text="Предпочтения в дизайне:", font=("Segoe UI", 10, "bold")).pack(anchor='w',
                                                                                                 pady=(0, 10))

        pref_text = scrolledtext.ScrolledText(main_frame, height=15, width=50)
        pref_text.pack(fill='both', expand=True)
        pref_text.insert("1.0", preferences)

        def save_preferences():
            new_pref = pref_text.get("1.0", tk.END).strip()
            try:
                self.db.update_client(self.client_id, None, None, preferences=new_pref)
                messagebox.showinfo("Успех", "Предпочтения сохранены!")
                pref_win.destroy()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")

        tk.Button(main_frame, text="Сохранить", command=save_preferences, bg='#805ad5', fg='white').pack(pady=10)

    def open_project_notes(self, event):
        """Открыть заметки по проекту"""
        selection = self.projects_tree.selection()
        if not selection:
            return

        item = self.projects_tree.item(selection[0])
        project_id = int(item['tags'][0])

        # Получаем проект
        projects = self.db.get_client_projects(self.client_id)
        project_data = next((p for p in projects if p[0] == project_id), None)

        if project_data:
            ProjectNotesWindow(self.window, project_data)