import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from models import DatabaseManager


class ProjectNotesWindow:
    """Окно заметок по проекту"""

    def __init__(self, parent, project_data):
        self.parent = parent
        self.project_id, self.project_name, self.status, self.progress, self.requirements, self.design_notes, self.dev_notes = project_data[
                                                                                                                               :7]
        self.db = DatabaseManager()

        self.window = tk.Toplevel(parent)
        self.window.title(f"Заметки по проекту: {self.project_name}")
        self.window.geometry("800x600")

        self.setup_ui()
        self.load_notes()

    def setup_ui(self):
        """Настройка интерфейса"""
        # Заголовок
        header_frame = tk.Frame(self.window, bg='#2d3748', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)

        title_label = tk.Label(header_frame,
                               text=f"📋 Проект: {self.project_name} | Статус: {self.status}",
                               font=("Segoe UI", 12, "bold"),
                               bg='#2d3748',
                               fg='white')
        title_label.pack(pady=15)

        # Основной контейнер с вкладками
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Вкладка 1: Требования клиента
        req_frame = ttk.Frame(notebook)
        notebook.add(req_frame, text="🎯 Требования клиента")
        self.setup_requirements_tab(req_frame)

        # Вкладка 2: Заметки дизайнера
        design_frame = ttk.Frame(notebook)
        notebook.add(design_frame, text="🎨 Заметки дизайнера")
        self.setup_design_tab(design_frame)

        # Вкладка 3: Заметки разработчика
        dev_frame = ttk.Frame(notebook)
        notebook.add(dev_frame, text="⚙️ Заметки разработчика")
        self.setup_dev_tab(dev_frame)

        # Вкладка 4: Прогресс
        progress_frame = ttk.Frame(notebook)
        notebook.add(progress_frame, text="📊 Прогресс")
        self.setup_progress_tab(progress_frame)

    def setup_requirements_tab(self, parent):
        """Настройка вкладки требований"""
        tk.Label(parent, text="Исходные требования клиента:",
                 font=("Segoe UI", 10, "bold")).pack(anchor='w', padx=20, pady=(20, 10))

        self.req_text = scrolledtext.ScrolledText(parent, height=15, width=80)
        self.req_text.pack(fill='both', expand=True, padx=20, pady=(0, 10))

        tk.Button(parent, text="💾 Сохранить требования",
                  bg='#3182ce',
                  fg='white',
                  relief='flat',
                  command=lambda: self.save_notes('requirements', self.req_text)).pack(pady=10)

    def setup_design_tab(self, parent):
        """Настройка вкладки дизайнера"""
        tk.Label(parent, text="Заметки дизайнера:",
                 font=("Segoe UI", 10, "bold")).pack(anchor='w', padx=20, pady=(20, 10))

        self.design_text = scrolledtext.ScrolledText(parent, height=15, width=80)
        self.design_text.pack(fill='both', expand=True, padx=20, pady=(0, 10))

        tk.Button(parent, text="💾 Сохранить заметки дизайнера",
                  bg='#805ad5',
                  fg='white',
                  relief='flat',
                  command=lambda: self.save_notes('design_notes', self.design_text)).pack(pady=10)

    def setup_dev_tab(self, parent):
        """Настройка вкладки разработчика"""
        tk.Label(parent, text="Заметки разработчика:",
                 font=("Segoe UI", 10, "bold")).pack(anchor='w', padx=20, pady=(20, 10))

        self.dev_text = scrolledtext.ScrolledText(parent, height=15, width=80)
        self.dev_text.pack(fill='both', expand=True, padx=20, pady=(0, 10))

        tk.Button(parent, text="💾 Сохранить заметки разработчика",
                  bg='#38a169',
                  fg='white',
                  relief='flat',
                  command=lambda: self.save_notes('dev_notes', self.dev_text)).pack(pady=10)

    def setup_progress_tab(self, parent):
        """Настройка вкладки прогресса"""
        progress_frame = tk.Frame(parent, padx=20, pady=20)
        progress_frame.pack(fill='both', expand=True)

        # Текущий прогресс
        tk.Label(progress_frame, text=f"Текущий прогресс: {self.progress}%",
                 font=("Segoe UI", 12, "bold")).pack(anchor='w', pady=(0, 10))

        # Ползунок прогресса
        self.progress_var = tk.IntVar(value=self.progress)
        progress_scale = tk.Scale(progress_frame,
                                  from_=0, to=100,
                                  orient='horizontal',
                                  variable=self.progress_var,
                                  length=400)
        progress_scale.pack(pady=20)

        # Обновление статуса
        tk.Label(progress_frame, text="Статус проекта:", font=("Segoe UI", 10, "bold")).pack(anchor='w', pady=(20, 5))

        self.status_var = tk.StringVar(value=self.status)
        status_combo = ttk.Combobox(progress_frame,
                                    textvariable=self.status_var,
                                    values=["📋 Планирование", "⚡ Разработка", "🔍 Тестирование", "✅ Завершен"],
                                    state="readonly",
                                    width=30)
        status_combo.pack(anchor='w', pady=(0, 20))

        # Кнопка сохранения
        def save_progress():
            try:
                self.db.update_project(self.project_id,
                                       progress=self.progress_var.get(),
                                       status=self.status_var.get())
                messagebox.showinfo("Успех", "Прогресс обновлен!")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось обновить: {e}")

        tk.Button(progress_frame, text="💾 Сохранить прогресс",
                  bg='#d69e2e',
                  fg='white',
                  relief='flat',
                  command=save_progress).pack()

    def load_notes(self):
        """Загрузить все заметки по проекту"""
        # Получаем актуальные данные
        projects = self.db.get_projects()
        current_project = next((p for p in projects if p[0] == self.project_id), None)

        if current_project:
            # requirements, design_notes, dev_notes находятся на позициях 5, 6, 7
            if len(current_project) > 5:
                self.req_text.delete("1.0", tk.END)
                self.req_text.insert("1.0", current_project[5] or "")

            if len(current_project) > 6:
                self.design_text.delete("1.0", tk.END)
                self.design_text.insert("1.0", current_project[6] or "")

            if len(current_project) > 7:
                self.dev_text.delete("1.0", tk.END)
                self.dev_text.insert("1.0", current_project[7] or "")

    def save_notes(self, note_type, text_widget):
        """Сохранить заметки определенного типа"""
        text = text_widget.get("1.0", tk.END).strip()

        try:
            if note_type == 'requirements':
                self.db.update_project(self.project_id, requirements=text)
            elif note_type == 'design_notes':
                self.db.update_project(self.project_id, design_notes=text)
            elif note_type == 'dev_notes':
                self.db.update_project(self.project_id, dev_notes=text)

            messagebox.showinfo("Успех", "Заметки сохранены!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")