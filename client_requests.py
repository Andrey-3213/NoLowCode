import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from models import DatabaseManager


class ClientRequestsWindow:
    """Окно управления запросами клиентов"""

    def __init__(self, parent, client_id=None, client_name=""):
        self.parent = parent
        self.client_id = client_id
        self.client_name = client_name
        self.db = DatabaseManager()

        self.window = tk.Toplevel(parent)
        self.window.title(f"Запросы клиента: {client_name}")
        self.window.geometry("1500x600")
        self.window.configure(bg='#f7fafc')

        self.setup_ui()
        self.load_requests()

    def setup_ui(self):
        """Настройка интерфейса"""
        # Заголовок
        header_frame = tk.Frame(self.window, bg='#2d3748', height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)

        title_label = tk.Label(header_frame,
                               text=f"📋 Запросы и пожелания клиента: {self.client_name}",
                               font=("Segoe UI", 14, "bold"),
                               bg='#2d3748',
                               fg='white')
        title_label.pack(pady=15)

        # Основной контейнер
        main_container = tk.Frame(self.window, bg='#f7fafc')
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        # Левая панель - форма добавления
        left_panel = tk.Frame(main_container, bg='white', width=300, relief='flat', borderwidth=1)
        left_panel.pack(side='left', fill='y', padx=(0, 20))
        left_panel.pack_propagate(False)

        form_title = tk.Label(left_panel,
                              text="➕ Добавить запрос",
                              font=("Segoe UI", 12, "bold"),
                              bg='white',
                              fg='#2d3748',
                              pady=15)
        form_title.pack(fill='x')

        form_frame = tk.Frame(left_panel, bg='white', padx=20)
        form_frame.pack(fill='both', expand=True)

        # Тип запроса
        tk.Label(form_frame, text="Тип запроса:", bg='white').pack(anchor='w', pady=(0, 5))
        self.request_type = ttk.Combobox(form_frame,
                                         values=["Дизайн", "Разработка", "Контент", "Другое"],
                                         state="readonly")
        self.request_type.pack(fill='x', pady=(0, 15))
        self.request_type.set("Дизайн")

        # Заголовок
        tk.Label(form_frame, text="Заголовок:", bg='white').pack(anchor='w', pady=(0, 5))
        self.title_entry = ttk.Entry(form_frame)
        self.title_entry.pack(fill='x', pady=(0, 15))

        # Описание
        tk.Label(form_frame, text="Описание:", bg='white').pack(anchor='w', pady=(0, 5))
        self.desc_text = scrolledtext.ScrolledText(form_frame, height=6, width=30)
        self.desc_text.pack(fill='x', pady=(0, 15))

        # Приоритет
        tk.Label(form_frame, text="Приоритет:", bg='white').pack(anchor='w', pady=(0, 5))
        self.priority = ttk.Combobox(form_frame,
                                     values=["Низкий", "Средний", "Высокий"],
                                     state="readonly")
        self.priority.pack(fill='x', pady=(0, 15))
        self.priority.set("Средний")

        # Назначить
        tk.Label(form_frame, text="Назначить:", bg='white').pack(anchor='w', pady=(0, 5))
        self.assigned_to = ttk.Combobox(form_frame,
                                        values=["Дизайнер", "Разработчик", "Контент-менеджер", "Менеджер проекта"],
                                        state="readonly")
        self.assigned_to.pack(fill='x', pady=(0, 20))

        # Кнопка добавления
        add_btn = tk.Button(form_frame,
                            text="Добавить запрос",
                            bg='#3182ce',
                            fg='white',
                            font=("Segoe UI", 10, "bold"),
                            relief='flat',
                            padx=20,
                            pady=10,
                            command=self.add_request)
        add_btn.pack(fill='x')

        # Правая панель - список запросов
        right_panel = tk.Frame(main_container, bg='white', relief='flat', borderwidth=1)
        right_panel.pack(side='right', fill='both', expand=True)

        list_title = tk.Label(right_panel,
                              text="📋 Список запросов",
                              font=("Segoe UI", 12, "bold"),
                              bg='white',
                              fg='#2d3748',
                              pady=15)
        list_title.pack(fill='x')

        # Таблица запросов
        self.tree = ttk.Treeview(right_panel,
                                 columns=("type", "title", "priority", "status", "assigned"),
                                 show="headings",
                                 height=20)

        self.tree.heading("type", text="Тип")
        self.tree.heading("title", text="Заголовок")
        self.tree.heading("priority", text="Приоритет")
        self.tree.heading("status", text="Статус")
        self.tree.heading("assigned", text="Исполнитель")

        self.tree.column("type", width=100)
        self.tree.column("title", width=200)
        self.tree.column("priority", width=80)
        self.tree.column("status", width=100)
        self.tree.column("assigned", width=120)

        scrollbar = ttk.Scrollbar(right_panel, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side='left', fill='both', expand=True, padx=20, pady=(0, 20))
        scrollbar.pack(side='right', fill='y', pady=(0, 20))

        # Кнопки управления
        btn_frame = tk.Frame(right_panel, bg='white')
        btn_frame.pack(fill='x', padx=20, pady=(0, 20))

        tk.Button(btn_frame,
                  text="Обновить",
                  command=self.load_requests,
                  bg='#718096',
                  fg='white',
                  relief='flat',
                  padx=15).pack(side='left')

        tk.Button(btn_frame,
                  text="Просмотреть",
                  command=self.view_request,
                  bg='#3182ce',
                  fg='white',
                  relief='flat',
                  padx=15).pack(side='left', padx=10)

        tk.Button(btn_frame,
                  text="Изменить статус",
                  command=self.change_status,
                  bg='#38a169',
                  fg='white',
                  relief='flat',
                  padx=15).pack(side='left')

    def add_request(self):
        """Добавить новый запрос"""
        request_type = self.request_type.get()
        title = self.title_entry.get().strip()
        description = self.desc_text.get("1.0", tk.END).strip()
        priority = self.priority.get()
        assigned = self.assigned_to.get() or ""

        if not title or not description:
            messagebox.showwarning("Внимание", "Заполните заголовок и описание!")
            return

        try:
            # Преобразуем для базы данных
            priority_map = {"Низкий": "low", "Средний": "medium", "Высокий": "high"}
            type_map = {"Дизайн": "design", "Разработка": "development",
                        "Контент": "content", "Другое": "other"}

            self.db.add_client_request(
                self.client_id,
                None,  # project_id можно будет привязать позже
                type_map.get(request_type, "other"),
                title,
                description,
                priority_map.get(priority, "medium"),
                assigned
            )

            messagebox.showinfo("Успех", "Запрос добавлен!")
            self.load_requests()
            self.clear_form()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить запрос: {e}")

    def load_requests(self):
        """Загрузить список запросов"""
        self.tree.delete(*self.tree.get_children())

        requests = self.db.get_client_requests(self.client_id)

        for req in requests:
            req_id, client_id, project_id, req_type, title, desc, priority, status, assigned, *_ = req

            # Преобразуем для отображения
            type_map = {"design": "🎨 Дизайн", "development": "⚙️ Разработка",
                        "content": "📝 Контент", "other": "📌 Другое"}
            status_map = {"pending": "⏳ Ожидание", "in_progress": "⚡ В работе",
                          "completed": "✅ Завершен"}
            priority_map = {"low": "🟢 Низкий", "medium": "🟡 Средний", "high": "🔴 Высокий"}

            self.tree.insert("", "end",
                             values=(type_map.get(req_type, "📌 Другое"),
                                     title,
                                     priority_map.get(priority, "🟡 Средний"),
                                     status_map.get(status, "⏳ Ожидание"),
                                     assigned or "Не назначен"),
                             tags=(str(req_id),))

    def view_request(self):
        """Просмотреть детали запроса"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите запрос для просмотра!")
            return

        item = self.tree.item(selection[0])
        req_id = int(item['tags'][0])

        # Получаем полную информацию о запросе
        requests = self.db.get_client_requests(self.client_id)
        req_data = next((r for r in requests if r[0] == req_id), None)

        if req_data:
            self.show_request_details(req_data)

    def show_request_details(self, req_data):
        """Показать детали запроса"""
        detail_win = tk.Toplevel(self.window)
        detail_win.title("Детали запроса")
        detail_win.geometry("500x400")

        req_id, client_id, project_id, req_type, title, desc, priority, status, assigned, created, updated = req_data

        # Отображение информации
        main_frame = tk.Frame(detail_win, padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)

        tk.Label(main_frame, text=title, font=("Segoe UI", 14, "bold")).pack(anchor='w', pady=(0, 10))

        # Инфо панель
        info_frame = tk.Frame(main_frame)
        info_frame.pack(fill='x', pady=(0, 20))

        tk.Label(info_frame, text=f"Тип: {req_type}", anchor='w').grid(row=0, column=0, sticky='w', pady=2)
        tk.Label(info_frame, text=f"Приоритет: {priority}", anchor='w').grid(row=1, column=0, sticky='w', pady=2)
        tk.Label(info_frame, text=f"Статус: {status}", anchor='w').grid(row=2, column=0, sticky='w', pady=2)
        tk.Label(info_frame, text=f"Исполнитель: {assigned or 'Не назначен'}", anchor='w').grid(row=3, column=0,
                                                                                                sticky='w', pady=2)
        tk.Label(info_frame, text=f"Создан: {created}", anchor='w').grid(row=4, column=0, sticky='w', pady=2)

        # Описание
        tk.Label(main_frame, text="Описание:", font=("Segoe UI", 10, "bold")).pack(anchor='w', pady=(0, 5))
        desc_text = scrolledtext.ScrolledText(main_frame, height=10, width=50)
        desc_text.pack(fill='both', expand=True)
        desc_text.insert("1.0", desc)
        desc_text.config(state='disabled')

    def change_status(self):
        """Изменить статус запроса"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите запрос!")
            return

        item = self.tree.item(selection[0])
        req_id = int(item['tags'][0])

        status_win = tk.Toplevel(self.window)
        status_win.title("Изменение статуса")
        status_win.geometry("300x200")

        tk.Label(status_win, text="Новый статус:", pady=10).pack()

        status_var = tk.StringVar(value="in_progress")

        ttk.Radiobutton(status_win, text="⏳ Ожидание", value="pending", variable=status_var).pack(anchor='w', padx=50)
        ttk.Radiobutton(status_win, text="⚡ В работе", value="in_progress", variable=status_var).pack(anchor='w',
                                                                                                      padx=50)
        ttk.Radiobutton(status_win, text="✅ Завершен", value="completed", variable=status_var).pack(anchor='w', padx=50)

        def save_status():
            self.db.update_request_status(req_id, status_var.get())
            messagebox.showinfo("Успех", "Статус обновлен!")
            status_win.destroy()
            self.load_requests()

        tk.Button(status_win, text="Сохранить", command=save_status, bg='#38a169', fg='white').pack(pady=20)

    def clear_form(self):
        """Очистить форму"""
        self.title_entry.delete(0, tk.END)
        self.desc_text.delete("1.0", tk.END)
        self.assigned_to.set('')