import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from models import DatabaseManager
from client_requests import ClientRequestsWindow
from client_notes import ClientNotesWindow
from project_notes import ProjectNotesWindow
from ai_assistant import AIAssistantWindow


class SimpleProjectManager:

    def open_ai_assistant(self):
        """Открыть AI помощника"""
        if hasattr(self, '_ai_window') and self._ai_window.window.winfo_exists():
            self._ai_window.window.lift()
        else:
            self._ai_window = AIAssistantWindow(self.root, self.user_role)

    def __init__(self, root, user_id, user_role, user_name):
        self.root = root
        self.user_id = user_id
        self.user_role = user_role
        self.user_name = user_name
        self.db = DatabaseManager()

        # Цветовая палитра
        self.colors = {
            'primary': '#3182ce',
            'primary_dark': '#2c5282',
            'secondary': '#718096',
            'success': '#38a169',
            'danger': '#e53e3e',
            'warning': '#d69e2e',
            'info': '#4299e1',
            'light': '#f7fafc',
            'dark': '#2d3748',
            'white': '#ffffff',
            'gray': '#e2e8f0',
            'card_bg': '#ffffff',
            'border': '#cbd5e0'
        }

        self.setup_styles()
        self.setup_window()
        self.init_database()
        self.create_widgets()
        self.refresh_data()
        if self.user_role == "client":
            self.debug_client_info()
        self.refresh_data()

    def debug_client_info(self):
        """Отладка информации о клиенте"""
        try:
            print("=== ОТЛАДКА КЛИЕНТА ===")
            print(f"user_id: {self.user_id}")
            print(f"user_name: {self.user_name}")
            print(f"user_role: {self.user_role}")

            # Проверим связь user_id с клиентом
            conn = self.db.get_connection()
            cursor = conn.cursor()

            # Ищем клиента по user_id
            cursor.execute("SELECT id, name, email, user_id FROM clients WHERE user_id = ?", (self.user_id,))
            client_by_user = cursor.fetchone()
            print(f"Клиент по user_id: {client_by_user}")

            # Ищем клиента по имени (если user_id не найден)
            cursor.execute("SELECT id, name, email, user_id FROM clients WHERE name = ? OR email = ?",
                           (self.user_name, self.user_name))
            client_by_name = cursor.fetchone()
            print(f"Клиент по имени/email: {client_by_name}")

            # Все клиенты для отладки
            cursor.execute("SELECT id, name, email, user_id FROM clients")
            all_clients = cursor.fetchall()
            print("\nВсе клиенты в БД:")
            for c in all_clients:
                print(f"  ID: {c[0]}, Name: {c[1]}, Email: {c[2]}, user_id: {c[3]}")

            # Проверим проекты этого клиента
            if client_by_user:
                cursor.execute("SELECT COUNT(*) FROM projects WHERE client_id = ?", (client_by_user[0],))
                project_count = cursor.fetchone()[0]
                print(f"\nПроектов для клиента ID {client_by_user[0]}: {project_count}")
            elif client_by_name:
                cursor.execute("SELECT COUNT(*) FROM projects WHERE client_id = ?", (client_by_name[0],))
                project_count = cursor.fetchone()[0]
                print(f"\nПроектов для клиента ID {client_by_name[0]}: {project_count}")

            conn.close()
            print("=======================\n")
        except Exception as e:
            print(f"Ошибка при отладке: {e}")
            import traceback
            traceback.print_exc()

    def setup_styles(self):
        """Настройка современных стилей"""
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Card.TFrame",
                        background=self.colors['card_bg'],
                        relief="flat",
                        borderwidth=1,
                        bordercolor=self.colors['border'])

        style.configure("Modern.TNotebook",
                        background=self.colors['light'],
                        borderwidth=0)
        style.configure("Modern.TNotebook.Tab",
                        padding=[20, 12],
                        font=("Segoe UI", 10, "bold"),
                        background=self.colors['gray'],
                        foreground=self.colors['dark'],
                        relief="flat",
                        borderwidth=0)
        style.map("Modern.TNotebook.Tab",
                  background=[("selected", self.colors['white']),
                              ("active", self.colors['light'])],
                  foreground=[("selected", self.colors['primary'])])

        style.configure("Primary.TButton",
                        padding=10,
                        font=("Segoe UI", 10, "bold"),
                        background=self.colors['primary'],
                        foreground="white",
                        borderwidth=0)
        style.map("Primary.TButton",
                  background=[("active", self.colors['primary_dark']),
                              ("disabled", self.colors['gray'])])

        style.configure("Success.TButton",
                        padding=10,
                        font=("Segoe UI", 10, "bold"),
                        background=self.colors['success'],
                        foreground="white",
                        borderwidth=0)

        style.configure("Danger.TButton",
                        padding=10,
                        font=("Segoe UI", 10, "bold"),
                        background=self.colors['danger'],
                        foreground="white",
                        borderwidth=0)

        style.configure("Modern.TEntry",
                        padding=8,
                        font=("Segoe UI", 10),
                        relief="flat",
                        borderwidth=1,
                        bordercolor=self.colors['border'])
        style.map("Modern.TEntry",
                  bordercolor=[("focus", self.colors['primary']),
                               ("active", self.colors['primary'])])

        style.configure("Modern.Treeview",
                        background=self.colors['white'],
                        fieldbackground=self.colors['white'],
                        foreground=self.colors['dark'],
                        rowheight=35,
                        font=("Segoe UI", 10),
                        borderwidth=0,
                        relief="flat")

        style.configure("Modern.Treeview.Heading",
                        background=self.colors['light'],
                        foreground=self.colors['dark'],
                        font=("Segoe UI", 10, "bold"),
                        relief="flat",
                        borderwidth=0,
                        padding=10)
        style.map("Modern.Treeview.Heading",
                  background=[("active", self.colors['gray'])])

    def setup_window(self):
        """Настройка главного окна"""
        role_title = "Администратор" if self.user_role == "admin" else "Клиент"
        self.root.title(f"🚀 No-Code Студия - {role_title}")
        self.root.geometry("1400x800")
        self.root.configure(bg=self.colors['light'])
        self.center_window()

    def center_window(self):
        """Центрирование окна на экране"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def init_database(self):
        """Инициализация базы данных"""
        # Уже делается в DatabaseManager.__init__()
        pass

    def create_widgets(self):
        """Создание всех виджетов интерфейса"""
        self.create_header()

        if self.user_role == "admin":
            self.create_tabs()
            self.setup_clients_tab()
            self.setup_projects_tab()
            self.setup_analytics_tab()
        else:
            self.setup_client_view()

    def create_header(self):
        """Создание заголовка приложения"""
        header_frame = tk.Frame(self.root,
                                bg=self.colors['dark'],
                                height=70)
        header_frame.pack(fill='x', side='top')
        header_frame.pack_propagate(False)

        logo_frame = tk.Frame(header_frame, bg=self.colors['dark'])
        logo_frame.pack(side='left', padx=25)

        logo_label = tk.Label(logo_frame,
                              text="🚀",
                              font=("Segoe UI", 24),
                              bg=self.colors['dark'],
                              fg="white")
        logo_label.pack(side='left')

        title_label = tk.Label(logo_frame,
                               text="No-Code Студия",
                               font=("Segoe UI", 16, "bold"),
                               bg=self.colors['dark'],
                               fg="white")
        title_label.pack(side='left', padx=10)

        user_frame = tk.Frame(header_frame, bg=self.colors['dark'])
        user_frame.pack(side='right', padx=25)

        if self.user_role == "admin":
            ai_btn = tk.Button(user_frame,
                               text="🤖 AI Помощник",
                               font=("Segoe UI", 10, "bold"),
                               bg='#805ad5',
                               fg='white',
                               relief="flat",
                               padx=15,
                               pady=5,
                               command=self.open_ai_assistant,
                               cursor="hand2")
            ai_btn.pack(side='left', padx=(0, 15))
            ai_btn.bind("<Enter>", lambda e: ai_btn.config(bg="#6b46c0"))
            ai_btn.bind("<Leave>", lambda e: ai_btn.config(bg="#805ad5"))

        user_icon = tk.Label(user_frame,
                             text="👤",
                             font=("Segoe UI", 14),
                             bg=self.colors['dark'],
                             fg="white")
        user_icon.pack(side='left')

        user_info = tk.Label(user_frame,
                             text=f"{self.user_name}",
                             font=("Segoe UI", 11),
                             bg=self.colors['dark'],
                             fg="#e2e8f0")
        user_info.pack(side='left', padx=(10, 5))

        role_color = self.colors['primary'] if self.user_role == 'admin' else self.colors['success']
        role_badge = tk.Label(user_frame,
                              text="Админ" if self.user_role == "admin" else "Клиент",
                              font=("Segoe UI", 9, "bold"),
                              bg=role_color,
                              fg="white",
                              padx=8,
                              pady=2)
        role_badge.pack(side='left', padx=5)

        logout_btn = tk.Button(user_frame,
                               text="Выйти",
                               font=("Segoe UI", 10),
                               bg=self.colors['danger'],
                               fg="white",
                               relief="flat",
                               padx=15,
                               pady=5,
                               command=self.logout,
                               cursor="hand2")
        logout_btn.pack(side='left', padx=(15, 0))
        logout_btn.bind("<Enter>", lambda e: logout_btn.config(bg="#c53030"))
        logout_btn.bind("<Leave>", lambda e: logout_btn.config(bg=self.colors['danger']))

    def logout(self):
        """Выход из системы"""
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти из аккаунта?"):
            # Закрываем текущее окно
            self.root.destroy()

            # Создаем новое окно входа прямо здесь
            import tkinter as tk
            from auth import LoginWindow

            def start_app(user_id, role, name):
                root = tk.Tk()
                from main_app import SimpleProjectManager
                app = SimpleProjectManager(root, user_id, role, name)
                root.mainloop()

            root = tk.Tk()
            login_win = LoginWindow(root, start_app)
            root.mainloop()

    def setup_client_view(self):
        """Настройка интерфейса для клиента"""
        main_container = tk.Frame(self.root, bg=self.colors['light'])
        main_container.pack(fill='both', expand=True, padx=30, pady=25)

        welcome_card = tk.Frame(main_container,
                                bg=self.colors['white'],
                                relief="flat")
        welcome_card.pack(fill='x', pady=(0, 25))

        welcome_label = tk.Label(welcome_card,
                                 text=f"👋 Добро пожаловать, {self.user_name}!",
                                 font=("Segoe UI", 20, "bold"),
                                 bg=self.colors['white'],
                                 fg=self.colors['dark'])
        welcome_label.pack(anchor='w', padx=25, pady=25)

        stats_frame = tk.Frame(main_container, bg=self.colors['light'])
        stats_frame.pack(fill='x', pady=(0, 25))

        stats_data = [
            ("📊 Всего проектов", "0", self.colors['primary']),
            ("⚡ В работе", "0", self.colors['warning']),
            ("✅ Завершено", "0", self.colors['success']),
            ("⏳ Ожидание", "0", self.colors['secondary'])
        ]

        self.stats_labels = {}
        for i, (title, value, color) in enumerate(stats_data):
            card = tk.Frame(stats_frame,
                            bg=color,
                            relief="flat",
                            width=180,
                            height=100)
            card.pack_propagate(False)
            card.grid(row=0, column=i, padx=(0 if i == 0 else 15, 0))

            title_label = tk.Label(card,
                                   text=title,
                                   font=("Segoe UI", 10),
                                   bg=color,
                                   fg="white",
                                   anchor='w')
            title_label.pack(fill='x', padx=15, pady=(15, 5))

            value_label = tk.Label(card,
                                   text=value,
                                   font=("Segoe UI", 24, "bold"),
                                   bg=color,
                                   fg="white")
            value_label.pack(anchor='w', padx=15)
            self.stats_labels[title] = value_label

        projects_card = tk.Frame(main_container,
                                 bg=self.colors['white'],
                                 relief="flat")
        projects_card.pack(fill='both', expand=True)

        table_header = tk.Frame(projects_card, bg=self.colors['white'])
        table_header.pack(fill='x', padx=25, pady=20)

        table_title = tk.Label(table_header,
                               text="📁 Мои проекты",
                               font=("Segoe UI", 16, "bold"),
                               bg=self.colors['white'],
                               fg=self.colors['dark'])
        table_title.pack(side='left')

        refresh_btn = tk.Button(table_header,
                                text="🔄 Обновить",
                                font=("Segoe UI", 10),
                                bg=self.colors['light'],
                                fg=self.colors['dark'],
                                relief="flat",
                                padx=15,
                                pady=5,
                                command=self.refresh_client_data,
                                cursor="hand2")
        refresh_btn.pack(side='right')
        refresh_btn.bind("<Enter>", lambda e: refresh_btn.config(bg=self.colors['gray']))
        refresh_btn.bind("<Leave>", lambda e: refresh_btn.config(bg=self.colors['light']))

        self.create_client_projects_table(projects_card)

        hint_frame = tk.Frame(main_container, bg=self.colors['light'])
        hint_frame.pack(fill='x', pady=(15, 0))

        hint_label = tk.Label(hint_frame,
                              text="💡 Нажмите F5 или кнопку 'Обновить' для обновления данных",
                              font=("Segoe UI", 9, "italic"),
                              bg=self.colors['light'],
                              fg=self.colors['secondary'])
        hint_label.pack()

        self.root.bind('<F5>', lambda e: self.refresh_client_data())

    def create_client_projects_table(self, parent):
        """Создание таблицы проектов для клиента"""
        table_frame = tk.Frame(parent, bg=self.colors['white'])
        table_frame.pack(fill='both', expand=True, padx=25, pady=(0, 25))

        self.client_projects_tree = ttk.Treeview(
            table_frame,
            columns=("project", "status", "progress", "requirements"),
            show="headings",
            height=12,
            style="Modern.Treeview"
        )

        columns_config = [
            ("project", "Проект", 300),
            ("status", "Статус", 200),
            ("progress", "Прогресс", 150),
            ("requirements", "Требования", 250)
        ]

        for col_id, heading, width in columns_config:
            self.client_projects_tree.heading(col_id, text=heading)
            self.client_projects_tree.column(col_id, width=width, anchor='center')

        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.client_projects_tree.yview)
        self.client_projects_tree.configure(yscrollcommand=scrollbar.set)

        self.client_projects_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Двойной клик для просмотра деталей
        self.client_projects_tree.bind("<Double-1>", self.view_client_project_details)

    def view_client_project_details(self, event):
        """Просмотр деталей проекта для клиента"""
        selection = self.client_projects_tree.selection()
        if not selection:
            return

        item = self.client_projects_tree.item(selection[0])
        project_name = item['values'][0]

        # Находим проект в базе данных
        projects = self.db.get_client_projects(self.user_id)
        project_data = next((p for p in projects if p[1] == project_name), None)

        if project_data:
            ProjectNotesWindow(self.root, project_data)

    def refresh_client_data(self):
        """Обновление данных для клиента"""
        try:
            if hasattr(self, 'client_projects_tree'):
                self.client_projects_tree.delete(*self.client_projects_tree.get_children())

                # Ищем клиента
                client_id = None
                conn = self.db.get_connection()
                cursor = conn.cursor()

                # Сначала ищем по user_id
                cursor.execute("SELECT id FROM clients WHERE user_id = ?", (self.user_id,))
                result = cursor.fetchone()

                if result:
                    client_id = result[0]
                    print(f"✅ Найден клиент по user_id: {client_id}")
                else:
                    # Если не нашли, пробуем по имени или email
                    cursor.execute("SELECT id FROM clients WHERE name = ? OR email = ?",
                                   (self.user_name, self.user_name))
                    result = cursor.fetchone()
                    if result:
                        client_id = result[0]
                        print(f"✅ Найден клиент по имени/email: {client_id}")

                conn.close()

                # Получаем проекты клиента
                projects = []
                if client_id:
                    projects = self.db.get_client_projects(client_id)
                    print(f"📊 Найдено проектов: {len(projects)}")
                else:
                    print(f"❌ Клиент не найден для user_id {self.user_id}")

                    # Попробуем создать клиента автоматически
                    if messagebox.askyesno("Клиент не найден",
                                           "Ваш профиль клиента не найден в базе. Создать новый профиль?"):
                        try:
                            # Создаем клиента
                            new_client_id = self.db.add_client(self.user_name, f"{self.user_name}@temp.com",
                                                               self.user_id)
                            messagebox.showinfo("Успех", "Профиль клиента создан!")
                            projects = self.db.get_client_projects(new_client_id)
                            client_id = new_client_id
                        except Exception as e:
                            print(f"Ошибка создания клиента: {e}")

                # Подсчет статистики
                total = len(projects)
                completed = len([p for p in projects if "Завершен" in str(p[2]) or "✅" in str(p[2])])
                in_progress = len([p for p in projects if "Разработка" in str(p[2]) or "⚡" in str(p[2])])
                planning = len([p for p in projects if "Планирование" in str(p[2]) or "📋" in str(p[2])])

                if hasattr(self, 'stats_labels'):
                    self.stats_labels["📊 Всего проектов"].config(text=str(total))
                    self.stats_labels["⚡ В работе"].config(text=str(in_progress))
                    self.stats_labels["✅ Завершено"].config(text=str(completed))
                    self.stats_labels["⏳ Ожидание"].config(text=str(planning))

                # Заполняем таблицу проектов
                if not projects:
                    self.client_projects_tree.insert("", "end",
                                                     values=("Нет проектов", "-", "-", "-"))
                else:
                    for project in projects:
                        # Распаковываем кортеж правильно
                        if len(project) >= 7:
                            project_id, name, status, progress, requirements, design_notes, dev_notes = project[:7]
                        else:
                            # Если структура другая, пробуем по индексам
                            project_id = project[0]
                            name = project[1] if len(project) > 1 else "Без названия"
                            status = project[2] if len(project) > 2 else "Неизвестно"
                            progress = project[3] if len(project) > 3 else 0
                            requirements = project[4] if len(project) > 4 else ""

                        # Определяем текст прогресса
                        if "Планирование" in str(status):
                            progress_text = "25%"
                        elif "Разработка" in str(status):
                            progress_text = "50%"
                        elif "Тестирование" in str(status):
                            progress_text = "75%"
                        elif "Завершен" in str(status):
                            progress_text = "100%"
                        elif progress is not None:
                            progress_text = f"{progress}%"
                        else:
                            progress_text = "0%"

                        # Обрезаем длинные требования
                        req_str = str(requirements) if requirements else ""
                        short_req = (req_str[:40] + '...') if len(req_str) > 40 else req_str

                        self.client_projects_tree.insert("", "end",
                                                         values=(str(name), str(status), progress_text, short_req),
                                                         tags=(str(project_id),))

        except Exception as e:
            print(f"❌ Ошибка обновления данных клиента: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")

    # ===== ВКЛАДКИ ДЛЯ АДМИНА =====
    def create_tabs(self):
        """Создание вкладок приложения для админа"""
        self.tab_control = ttk.Notebook(self.root, style="Modern.TNotebook")
        self.tab_control.pack(expand=1, fill="both", padx=20, pady=10)

        self.tab_clients = ttk.Frame(self.tab_control)
        self.tab_projects = ttk.Frame(self.tab_control)
        self.tab_analytics = ttk.Frame(self.tab_control)

        self.tab_control.add(self.tab_clients, text='👥 Клиенты')
        self.tab_control.add(self.tab_projects, text='📁 Проекты')
        self.tab_control.add(self.tab_analytics, text='📊 Аналитика')

    def setup_clients_tab(self):
        """Настройка вкладки клиентов для админа"""
        main_container = tk.Frame(self.tab_clients, bg=self.colors['light'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        left_panel = tk.Frame(main_container, bg=self.colors['white'], width=350)
        left_panel.pack(side='left', fill='y', padx=(0, 20))
        left_panel.pack_propagate(False)

        form_title = tk.Label(left_panel,
                              text="➕ Добавить клиента",
                              font=("Segoe UI", 14, "bold"),
                              bg=self.colors['white'],
                              fg=self.colors['dark'],
                              padx=25,
                              pady=25)
        form_title.pack(anchor='w')

        form_content = tk.Frame(left_panel, bg=self.colors['white'])
        form_content.pack(fill='both', expand=True, padx=25)

        name_label = tk.Label(form_content,
                              text="Имя клиента",
                              font=("Segoe UI", 10, "bold"),
                              bg=self.colors['white'],
                              fg=self.colors['dark'])
        name_label.pack(anchor='w', pady=(0, 8))

        self.client_name_entry = ttk.Entry(form_content,
                                           width=30,
                                           font=("Segoe UI", 10),
                                           style="Modern.TEntry")
        self.client_name_entry.pack(pady=(0, 20))

        email_label = tk.Label(form_content,
                               text="Email",
                               font=("Segoe UI", 10, "bold"),
                               bg=self.colors['white'],
                               fg=self.colors['dark'])
        email_label.pack(anchor='w', pady=(0, 8))

        self.client_email_entry = ttk.Entry(form_content,
                                            width=30,
                                            font=("Segoe UI", 10),
                                            style="Modern.TEntry")
        self.client_email_entry.pack(pady=(0, 20))

        notes_label = tk.Label(form_content,
                               text="Заметки (опционально)",
                               font=("Segoe UI", 10, "bold"),
                               bg=self.colors['white'],
                               fg=self.colors['dark'])
        notes_label.pack(anchor='w', pady=(0, 8))

        self.client_notes_entry = scrolledtext.ScrolledText(form_content, height=3, width=30)
        self.client_notes_entry.pack(pady=(0, 20))

        add_btn = ttk.Button(form_content,
                             text="Добавить клиента",
                             style="Primary.TButton",
                             command=self.add_client)
        add_btn.pack(fill='x', pady=(0, 10))

        # Кнопки для управления выбранным клиентом
        self.selected_client_frame = tk.Frame(form_content, bg=self.colors['white'])
        self.selected_client_frame.pack(fill='x', pady=(10, 0))

        self.requests_btn = ttk.Button(self.selected_client_frame,
                                       text="📋 Запросы клиента",
                                       style="Success.TButton",
                                       command=self.open_client_requests,
                                       state='disabled')
        self.requests_btn.pack(fill='x', pady=(0, 5))

        right_panel = tk.Frame(main_container, bg=self.colors['white'])
        right_panel.pack(side='right', fill='both', expand=True)

        # УБРАНА КНОПКА ОБНОВИТЬ, оставлен только заголовок
        table_header = tk.Frame(right_panel, bg=self.colors['white'])
        table_header.pack(fill='x', padx=25, pady=25)

        table_title = tk.Label(table_header,
                               text="👥 Список клиентов",
                               font=("Segoe UI", 14, "bold"),
                               bg=self.colors['white'],
                               fg=self.colors['dark'])
        table_title.pack(side='left')

        self.create_clients_table(right_panel)

    def create_clients_table(self, parent):
        """Создание таблицы клиентов для админа"""
        table_frame = tk.Frame(parent, bg=self.colors['white'])
        table_frame.pack(fill='both', expand=True, padx=25, pady=(0, 25))

        self.clients_tree = ttk.Treeview(
            table_frame,
            columns=("name", "email", "notes", "actions"),
            show="headings",
            height=15,
            style="Modern.Treeview"
        )

        self.clients_tree.heading("name", text="Имя клиента")
        self.clients_tree.heading("email", text="Email")
        self.clients_tree.heading("notes", text="Заметки")
        self.clients_tree.heading("actions", text="Действия")
        self.clients_tree.column("name", width=200, anchor='w')
        self.clients_tree.column("email", width=200, anchor='w')
        self.clients_tree.column("notes", width=250, anchor='w')
        self.clients_tree.column("actions", width=120, anchor='center')

        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.clients_tree.yview)
        self.clients_tree.configure(yscrollcommand=scrollbar.set)

        self.clients_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self.clients_tree.bind("<Button-1>", self.on_client_click)
        self.clients_tree.bind("<<TreeviewSelect>>", self.on_client_select)

    def on_client_click(self, event):
        """Обработчик кликов по таблице клиентов"""
        if self.user_role != "admin":
            return

        region = self.clients_tree.identify("region", event.x, event.y)
        if region == "cell":
            col = self.clients_tree.identify_column(event.x)
            item_id = self.clients_tree.identify_row(event.y)

            if col == "#4" and item_id:  # Колонка "Действия"
                client_id = int(self.clients_tree.item(item_id, "tags")[0])
                values = self.clients_tree.item(item_id, "values")
                name, email = values[0], values[1]

                bbox = self.clients_tree.bbox(item_id, "actions")
                if bbox:
                    mid_x = bbox[0] + bbox[2] // 2
                    if event.x < mid_x:
                        self.open_edit_client_window(client_id, name, email)
                    else:
                        self.delete_client_by_id(client_id, name)

    def on_client_select(self, event):
        """Обработчик выбора клиента"""
        selection = self.clients_tree.selection()
        if selection:
            self.requests_btn.config(state='normal')
        else:
            self.requests_btn.config(state='disabled')

    def open_client_requests(self):
        """Открыть окно запросов клиента"""
        selection = self.clients_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите клиента!")
            return

        item = self.clients_tree.item(selection[0])
        client_id = int(item['tags'][0])
        client_name = item['values'][0]

        ClientRequestsWindow(self.root, client_id, client_name)

    def open_edit_client_window(self, client_id, name, email):
        """Открытие окна редактирования клиента"""
        if self.user_role != "admin":
            return

        # Получаем полные данные о клиенте
        client = self.db.get_client_by_id(client_id)
        if not client:
            return

        client_name, client_email, notes, preferences, user_id = client[1], client[2], client[3], client[4], client[5]

        win = tk.Toplevel(self.root)
        win.title("✏️ Редактирование клиента")
        win.geometry("500x400")
        win.configure(bg=self.colors['light'])
        win.transient(self.root)
        win.grab_set()

        win.update_idletasks()
        width = win.winfo_width()
        height = win.winfo_height()
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')

        form_frame = ttk.Frame(win, style="Card.TFrame", padding=25)
        form_frame.pack(fill='both', expand=True, padx=20, pady=20)

        ttk.Label(form_frame, text="Имя клиента:").grid(row=0, column=0, sticky='w', pady=10)
        name_entry = ttk.Entry(form_frame, width=30, style="Modern.TEntry")
        name_entry.insert(0, client_name)
        name_entry.grid(row=0, column=1, pady=10, padx=(10, 0))

        ttk.Label(form_frame, text="Email:").grid(row=1, column=0, sticky='w', pady=10)
        email_entry = ttk.Entry(form_frame, width=30, style="Modern.TEntry")
        email_entry.insert(0, client_email)
        email_entry.grid(row=1, column=1, pady=10, padx=(10, 0))

        ttk.Label(form_frame, text="Заметки:").grid(row=2, column=0, sticky='w', pady=10)
        notes_text = scrolledtext.ScrolledText(form_frame, height=6, width=30)
        notes_text.insert("1.0", notes or "")
        notes_text.grid(row=2, column=1, pady=10, padx=(10, 0))

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)

        def save_changes():
            new_name = name_entry.get().strip()
            new_email = email_entry.get().strip()
            new_notes = notes_text.get("1.0", tk.END).strip()

            if not new_name or not new_email:
                messagebox.showwarning("Внимание", "Имя и email обязательны для заполнения!")
                return

            try:
                self.db.update_client(client_id, new_name, new_email, notes=new_notes)

                # Обновляем также пользователя, если есть user_id
                if user_id:
                    from auth import AuthManager
                    conn = self.db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute("UPDATE users SET name = ?, email = ? WHERE id = ?",
                                   (new_name, new_email, user_id))
                    conn.commit()
                    conn.close()

                self.refresh_data()
                messagebox.showinfo("Успех", "Данные клиента обновлены!")
                win.destroy()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось обновить данные:\n{str(e)}")

        ttk.Button(button_frame, text="💾 Сохранить", style="Primary.TButton",
                   command=save_changes).pack(side='left', padx=5)
        ttk.Button(button_frame, text="❌ Отмена", command=win.destroy).pack(side='left', padx=5)

    def delete_client_by_id(self, client_id, name):
        """Удаление клиента"""
        if self.user_role != "admin":
            return

        if not messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить клиента '{name}'?"):
            return

        try:
            projects = self.db.get_client_projects(client_id)
            project_count = len(projects)

            if project_count > 0:
                messagebox.showerror("Ошибка",
                                     f"Нельзя удалить клиента '{name}'!\nУ него есть {project_count} проект(ов).")
                return

            client = self.db.get_client_by_id(client_id)
            user_id = client[5] if len(client) > 5 else None

            self.db.delete_client(client_id)

            if user_id:
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
                conn.commit()
                conn.close()

            self.refresh_data()
            messagebox.showinfo("Успех", f"Клиент '{name}' удалён!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить клиента:\n{str(e)}")

    def setup_projects_tab(self):
        """Настройка вкладки проектов для админа"""
        main_container = tk.Frame(self.tab_projects, bg=self.colors['light'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        left_panel = tk.Frame(main_container, bg=self.colors['white'], width=350)
        left_panel.pack(side='left', fill='y', padx=(0, 20))
        left_panel.pack_propagate(False)

        form_title = tk.Label(left_panel,
                              text="➕ Создать проект",
                              font=("Segoe UI", 14, "bold"),
                              bg=self.colors['white'],
                              fg=self.colors['dark'],
                              padx=25,
                              pady=25)
        form_title.pack(anchor='w')

        form_content = tk.Frame(left_panel, bg=self.colors['white'])
        form_content.pack(fill='both', expand=True, padx=25)

        name_label = tk.Label(form_content,
                              text="Название проекта",
                              font=("Segoe UI", 10, "bold"),
                              bg=self.colors['white'],
                              fg=self.colors['dark'])
        name_label.pack(anchor='w', pady=(0, 8))

        self.project_name_entry = ttk.Entry(form_content,
                                            width=30,
                                            font=("Segoe UI", 10),
                                            style="Modern.TEntry")
        self.project_name_entry.pack(pady=(0, 20))

        client_label = tk.Label(form_content,
                                text="Клиент",
                                font=("Segoe UI", 10, "bold"),
                                bg=self.colors['white'],
                                fg=self.colors['dark'])
        client_label.pack(anchor='w', pady=(0, 8))

        self.client_combobox = ttk.Combobox(form_content,
                                            width=28,
                                            font=("Segoe UI", 10),
                                            state="readonly")
        self.client_combobox.pack(pady=(0, 20))

        status_label = tk.Label(form_content,
                                text="Статус",
                                font=("Segoe UI", 10, "bold"),
                                bg=self.colors['white'],
                                fg=self.colors['dark'])
        status_label.pack(anchor='w', pady=(0, 8))

        self.status_combobox = ttk.Combobox(
            form_content,
            values=["📋 Планирование", "⚡ Разработка", "🔍 Тестирование", "✅ Завершен"],
            width=28,
            font=("Segoe UI", 10),
            state="readonly"
        )
        self.status_combobox.pack(pady=(0, 20))
        self.status_combobox.set("📋 Планирование")

        requirements_label = tk.Label(form_content,
                                      text="Требования клиента (опционально)",
                                      font=("Segoe UI", 10, "bold"),
                                      bg=self.colors['white'],
                                      fg=self.colors['dark'])
        requirements_label.pack(anchor='w', pady=(0, 8))

        self.requirements_text = scrolledtext.ScrolledText(form_content, height=4, width=30)
        self.requirements_text.pack(pady=(0, 20))

        add_btn = ttk.Button(form_content,
                             text="Создать проект",
                             style="Primary.TButton",
                             command=self.add_project)
        add_btn.pack(fill='x', pady=(0, 10))

        right_panel = tk.Frame(main_container, bg=self.colors['white'])
        right_panel.pack(side='right', fill='both', expand=True)

        # УБРАНА КНОПКА ОБНОВИТЬ, оставлен только заголовок
        table_header = tk.Frame(right_panel, bg=self.colors['white'])
        table_header.pack(fill='x', padx=25, pady=25)

        table_title = tk.Label(table_header,
                               text="📁 Список проектов",
                               font=("Segoe UI", 14, "bold"),
                               bg=self.colors['white'],
                               fg=self.colors['dark'])
        table_title.pack(side='left')

        self.create_projects_table(right_panel)

    def create_projects_table(self, parent):
        """Создание таблицы проектов для админа"""
        table_frame = tk.Frame(parent, bg=self.colors['white'])
        table_frame.pack(fill='both', expand=True, padx=25, pady=(0, 25))

        self.projects_tree = ttk.Treeview(
            table_frame,
            columns=("project", "client", "status", "progress", "requirements", "actions"),
            show="headings",
            height=15,
            style="Modern.Treeview"
        )

        columns = [
            ("project", "Проект", 200),
            ("client", "Клиент", 150),
            ("status", "Статус", 120),
            ("progress", "Прогресс", 80),
            ("requirements", "Требования", 200),
            ("actions", "Действия", 100)
        ]

        for col_id, heading, width in columns:
            self.projects_tree.heading(col_id, text=heading)
            self.projects_tree.column(col_id, width=width, anchor='center')

        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.projects_tree.yview)
        self.projects_tree.configure(yscrollcommand=scrollbar.set)

        self.projects_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self.projects_tree.bind("<Button-1>", self.on_project_click)
        self.projects_tree.bind("<Double-1>", self.on_project_double_click)

    def on_project_click(self, event):
        """Обработчик кликов по таблице проектов"""
        if self.user_role != "admin":
            return

        region = self.projects_tree.identify("region", event.x, event.y)
        if region == "cell":
            col = self.projects_tree.identify_column(event.x)
            item_id = self.projects_tree.identify_row(event.y)

            if col == "#6" and item_id:  # Колонка "Действия"
                project_id = int(self.projects_tree.item(item_id, "tags")[0])
                values = self.projects_tree.item(item_id, "values")
                name = values[0]

                bbox = self.projects_tree.bbox(item_id, "actions")
                if bbox:
                    mid_x = bbox[0] + bbox[2] // 2
                    if event.x < mid_x:
                        # Получаем данные проекта
                        projects = self.db.get_projects()
                        project_data = next((p for p in projects if p[0] == project_id), None)
                        if project_data:
                            client_id = project_data[8]  # client_id
                            status = project_data[3]
                            self.open_edit_project_window(project_id, name, client_id, status)
                    else:
                        self.delete_project_by_id(project_id, name)

    def on_project_double_click(self, event):
        """Обработчик двойного клика по проекту"""
        selection = self.projects_tree.selection()
        if not selection:
            return

        item = self.projects_tree.item(selection[0])
        project_id = int(item['tags'][0])

        # Находим проект в базе данных
        projects = self.db.get_projects()
        project_data = next((p for p in projects if p[0] == project_id), None)

        if project_data:
            ProjectNotesWindow(self.root, project_data)

    def open_edit_project_window(self, project_id, name, client_id, status):
        """Открытие окна редактирования проекта"""
        if self.user_role != "admin":
            return

        clients = self.db.get_clients()
        client_names = [c[1] for c in clients]
        client_id_map = {c[1]: c[0] for c in clients}
        current_client_name = next((c[1] for c in clients if c[0] == client_id), "")

        win = tk.Toplevel(self.root)
        win.title("✏️ Редактирование проекта")
        win.geometry("500x350")
        win.configure(bg=self.colors['light'])
        win.transient(self.root)
        win.grab_set()

        win.update_idletasks()
        width = win.winfo_width()
        height = win.winfo_height()
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')

        form_frame = ttk.Frame(win, style="Card.TFrame", padding=25)
        form_frame.pack(fill='both', expand=True, padx=20, pady=20)

        ttk.Label(form_frame, text="Название проекта:").grid(row=0, column=0, sticky='w', pady=10)
        name_entry = ttk.Entry(form_frame, width=30, style="Modern.TEntry")
        name_entry.insert(0, name)
        name_entry.grid(row=0, column=1, pady=10, padx=(10, 0))

        ttk.Label(form_frame, text="Клиент:").grid(row=1, column=0, sticky='w', pady=10)
        client_var = tk.StringVar(value=current_client_name)
        client_combo = ttk.Combobox(form_frame, textvariable=client_var,
                                    values=client_names, state="readonly", width=28)
        client_combo.grid(row=1, column=1, pady=10, padx=(10, 0))

        ttk.Label(form_frame, text="Статус:").grid(row=2, column=0, sticky='w', pady=10)
        status_var = tk.StringVar(value=status)
        status_combo = ttk.Combobox(form_frame, textvariable=status_var,
                                    values=["📋 Планирование", "⚡ Разработка", "🔍 Тестирование", "✅ Завершен"],
                                    state="readonly", width=28)
        status_combo.grid(row=2, column=1, pady=10, padx=(10, 0))

        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)

        def save_changes():
            new_name = name_entry.get().strip()
            new_client_name = client_var.get()
            new_status = status_var.get()

            if not all([new_name, new_client_name, new_status]):
                messagebox.showwarning("Внимание", "Все поля обязательны для заполнения!")
                return

            new_client_id = client_id_map.get(new_client_name)
            if new_client_id is None:
                messagebox.showerror("Ошибка", "Выбранный клиент не найден!")
                return

            progress = 0
            if "Планирование" in new_status:
                progress = 25
            elif "Разработка" in new_status:
                progress = 50
            elif "Тестирование" in new_status:
                progress = 75
            elif "Завершен" in new_status:
                progress = 100

            try:
                self.db.update_project(project_id,
                                       project_name=new_name,
                                       client_id=new_client_id,
                                       status=new_status,
                                       progress=progress)
                self.refresh_data()
                messagebox.showinfo("Успех", "Данные проекта обновлены!")
                win.destroy()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось обновить данные:\n{str(e)}")

        ttk.Button(button_frame, text="💾 Сохранить", style="Primary.TButton",
                   command=save_changes).pack(side='left', padx=5)
        ttk.Button(button_frame, text="❌ Отмена", command=win.destroy).pack(side='left', padx=5)

    def delete_project_by_id(self, project_id, name):
        """Удаление проекта"""
        if self.user_role != "admin":
            return

        if not messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите удалить проект '{name}'?"):
            return

        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
            conn.commit()
            conn.close()

            self.refresh_data()
            messagebox.showinfo("Успех", f"Проект '{name}' удалён!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить проект:\n{str(e)}")

    def setup_analytics_tab(self):
        """Настройка вкладки аналитики для админа"""
        main_container = tk.Frame(self.tab_analytics, bg=self.colors['light'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)

        stats_frame = tk.Frame(main_container, bg=self.colors['white'])
        stats_frame.pack(fill='x', pady=(0, 20))

        stats_title = tk.Label(stats_frame,
                               text="📊 Общая статистика",
                               font=("Segoe UI", 16, "bold"),
                               bg=self.colors['white'],
                               fg=self.colors['dark'],
                               padx=25,
                               pady=20)
        stats_title.pack(anchor='w')

        stats_content = tk.Frame(stats_frame, bg=self.colors['white'])
        stats_content.pack(fill='x', padx=25, pady=(0, 20))

        self.clients_count = tk.Label(stats_content,
                                      text="👥 Клиенты: 0",
                                      font=("Segoe UI", 12),
                                      bg=self.colors['white'],
                                      fg=self.colors['dark'])
        self.clients_count.grid(row=0, column=0, padx=20, pady=10, sticky='w')

        self.projects_count = tk.Label(stats_content,
                                       text="📁 Проекты: 0",
                                       font=("Segoe UI", 12),
                                       bg=self.colors['white'],
                                       fg=self.colors['dark'])
        self.projects_count.grid(row=0, column=1, padx=20, pady=10, sticky='w')

        self.active_count = tk.Label(stats_content,
                                     text="⚡ Активные: 0",
                                     font=("Segoe UI", 12),
                                     bg=self.colors['white'],
                                     fg=self.colors['dark'])
        self.active_count.grid(row=0, column=2, padx=20, pady=10, sticky='w')

        self.completed_count = tk.Label(stats_content,
                                        text="✅ Завершено: 0",
                                        font=("Segoe UI", 12),
                                        bg=self.colors['white'],
                                        fg=self.colors['dark'])
        self.completed_count.grid(row=0, column=3, padx=20, pady=10, sticky='w')

        analytics_frame = tk.Frame(main_container, bg=self.colors['white'])
        analytics_frame.pack(fill='both', expand=True)

        analytics_title = tk.Label(analytics_frame,
                                   text="📈 Детальная аналитика",
                                   font=("Segoe UI", 16, "bold"),
                                   bg=self.colors['white'],
                                   fg=self.colors['dark'],
                                   padx=25,
                                   pady=20)
        analytics_title.pack(anchor='w')

        self.analytics_text = tk.Text(analytics_frame,
                                      height=15,
                                      width=80,
                                      font=("Consolas", 10),
                                      wrap='word',
                                      bg=self.colors['white'],
                                      fg=self.colors['dark'])
        self.analytics_text.pack(fill='both', expand=True, padx=25, pady=(0, 20))

    def refresh_tables(self):
        """Обновление данных в таблицах"""
        if self.user_role != "admin":
            return

        # Обновление таблицы клиентов
        if hasattr(self, 'clients_tree'):
            self.clients_tree.delete(*self.clients_tree.get_children())
            for client in self.db.get_clients():
                client_id, name, email, notes, _ = client
                # Обрезаем длинные заметки для отображения
                short_notes = (notes[:50] + '...') if notes and len(notes) > 50 else (notes or "")
                self.clients_tree.insert("", "end",
                                         values=(name, email, short_notes, "✏️ 🗑️"),
                                         tags=(str(client_id),))

        # Обновление таблицы проектов
        if hasattr(self, 'projects_tree'):
            self.projects_tree.delete(*self.projects_tree.get_children())
            for project in self.db.get_projects():
                project_id, name, client_name, status, progress, requirements, design_notes, dev_notes, client_id = project

                if "Планирование" in status:
                    progress_text = "25%"
                elif "Разработка" in status:
                    progress_text = "50%"
                elif "Тестирование" in status:
                    progress_text = "75%"
                elif "Завершен" in status:
                    progress_text = "100%"
                elif progress is not None:
                    progress_text = f"{progress}%"
                else:
                    progress_text = "0%"

                # Обрезаем длинные требования для отображения
                short_req = (requirements[:40] + '...') if requirements and len(requirements) > 40 else (
                            requirements or "")

                self.projects_tree.insert("", "end",
                                          values=(name, client_name, status, progress_text, short_req, "✏️ 🗑️"),
                                          tags=(str(project_id),))

    def update_client_combobox(self):
        """Обновление списка клиентов в выпадающем меню"""
        if hasattr(self, 'client_combobox') and self.user_role == "admin":
            clients = self.db.get_clients()
            self.client_combobox['values'] = [client[1] for client in clients]

    def refresh_data(self):
        """Обновление всех данных в интерфейсе"""
        if self.user_role == "admin":
            self.update_client_combobox()
            self.refresh_tables()
            self.update_analytics()
        else:
            self.refresh_client_data()

    def add_client(self):
        """Добавление нового клиента"""
        if self.user_role != "admin":
            messagebox.showerror("Ошибка", "У вас нет прав для выполнения этого действия!")
            return

        name = self.client_name_entry.get().strip()
        email = self.client_email_entry.get().strip()
        notes = self.client_notes_entry.get("1.0", tk.END).strip()

        if not name or not email:
            messagebox.showwarning("Внимание", "Пожалуйста, заполните обязательные поля!")
            return

        try:
            from auth import AuthManager

            # Создаем пользователя
            password_hash, salt = AuthManager.hash_password("")
            user_id = self.db.create_user(email, password_hash, salt, "client", name)

            # Создаем клиента
            self.db.add_client(name, email, user_id, notes)

            # Очищаем поля
            self.client_name_entry.delete(0, 'end')
            self.client_email_entry.delete(0, 'end')
            self.client_notes_entry.delete("1.0", tk.END)
            self.refresh_data()

            messagebox.showinfo("Успех", f"Клиент '{name}' успешно добавлен!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить клиента:\n{str(e)}")

    def add_project(self):
        """Добавление нового проекта"""
        if self.user_role != "admin":
            messagebox.showerror("Ошибка", "У вас нет прав для выполнения этого действия!")
            return

        name = self.project_name_entry.get().strip()
        client_name = self.client_combobox.get()
        status = self.status_combobox.get()
        requirements = self.requirements_text.get("1.0", tk.END).strip()

        if not name or not client_name:
            messagebox.showwarning("Внимание", "Пожалуйста, заполните обязательные поля!")
            return

        try:
            # Находим клиента по имени
            clients = self.db.get_clients()
            client = next((c for c in clients if c[1] == client_name), None)

            if not client:
                messagebox.showerror("Ошибка", "Клиент не найден!")
                return

            client_id = client[0]

            progress = 0
            if "Планирование" in status:
                progress = 25
            elif "Разработка" in status:
                progress = 50
            elif "Тестирование" in status:
                progress = 75
            elif "Завершен" in status:
                progress = 100

            # Здесь client_id передается правильно
            self.db.add_project(name, client_id, status, progress, requirements)

            # Очищаем поля
            self.project_name_entry.delete(0, 'end')
            self.client_combobox.set('')
            self.requirements_text.delete("1.0", tk.END)
            self.refresh_data()

            messagebox.showinfo("Успех", f"Проект '{name}' успешно создан!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать проект:\n{str(e)}")

    def update_analytics(self):
        """Обновление аналитики"""
        if self.user_role != "admin":
            return

        try:
            clients = self.db.get_clients()
            projects = self.db.get_projects()

            self.clients_count.config(text=f"👥 Клиенты: {len(clients)}")
            self.projects_count.config(text=f"📁 Проекты: {len(projects)}")

            active = len([p for p in projects if "Разработка" in p[3]])
            completed = len([p for p in projects if "Завершен" in p[3]])

            self.active_count.config(text=f"⚡ Активные: {active}")
            self.completed_count.config(text=f"✅ Завершено: {completed}")

            total_projects = len(projects)
            status_count = {}

            for project in projects:
                status = project[3]
                status_count[status] = status_count.get(status, 0) + 1

            analytics_text = "=" * 50 + "\n"
            analytics_text += "📊 ОБЩАЯ СТАТИСТИКА\n"
            analytics_text += "=" * 50 + "\n\n"
            analytics_text += f"• Всего клиентов: {len(clients)}\n"
            analytics_text += f"• Всего проектов: {total_projects}\n"
            analytics_text += f"• Активных проектов: {active}\n"
            analytics_text += f"• Завершённых проектов: {completed}\n\n"

            analytics_text += "=" * 50 + "\n"
            analytics_text += "📈 РАСПРЕДЕЛЕНИЕ ПО СТАТУСАМ\n"
            analytics_text += "=" * 50 + "\n\n"

            for status, count in sorted(status_count.items()):
                percentage = (count / total_projects * 100) if total_projects > 0 else 0
                bar = "█" * int(percentage / 5)
                analytics_text += f"{status}:\n"
                analytics_text += f"  {bar} {count} ({percentage:.1f}%)\n\n"

            self.analytics_text.delete(1.0, tk.END)
            self.analytics_text.insert(1.0, analytics_text)

        except Exception as e:
            print(f"❌ Ошибка обновления аналитики: {e}")
            self.analytics_text.delete(1.0, tk.END)
            self.analytics_text.insert(1.0, f"Ошибка загрузки аналитики: {e}")