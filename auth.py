import hashlib
import secrets
import tkinter as tk
from tkinter import ttk, messagebox
from models import DatabaseManager


class AuthManager:
    """Менеджер авторизации"""

    @staticmethod
    def hash_password(password, salt=None):
        """Хеширование пароля с солью"""
        if salt is None:
            salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return password_hash, salt

    @staticmethod
    def verify_password(password, stored_hash, salt):
        """Проверка пароля"""
        password_hash, _ = AuthManager.hash_password(password, salt)
        return password_hash == stored_hash


class LoginWindow:
    """Окно авторизации"""

    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.db = DatabaseManager()
        self.setup_window()
        self.create_widgets()
        self.init_default_users()

    def setup_window(self):
        """Настройка окна входа"""
        self.root.title("Вход в систему - No-Code Студия")
        self.root.geometry("500x550")
        self.root.configure(bg='#667eea')
        self.root.resizable(False, False)
        self.center_window()

    def center_window(self):
        """Центрирование окна на экране"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создание виджетов авторизации"""
        # Главный контейнер
        main_container = tk.Frame(self.root, bg='#667eea')
        main_container.pack(fill='both', expand=True, padx=30, pady=30)

        # Логотип и заголовок
        header_frame = tk.Frame(main_container, bg='#667eea')
        header_frame.pack(pady=(0, 30))

        logo_label = tk.Label(header_frame,
                              text="🚀",
                              font=("Segoe UI", 48),
                              bg='#667eea',
                              fg='white')
        logo_label.pack()

        title_label = tk.Label(header_frame,
                               text="No-Code Студия",
                               font=("Segoe UI", 24, "bold"),
                               bg='#667eea',
                               fg='white')
        title_label.pack(pady=(10, 5))

        subtitle_label = tk.Label(header_frame,
                                  text="Управление проектами без кода",
                                  font=("Segoe UI", 12),
                                  bg='#667eea',
                                  fg='#e2e8f0')
        subtitle_label.pack()

        # Карточка входа
        login_card = tk.Frame(main_container,
                              bg='white',
                              relief='flat',
                              borderwidth=1)
        login_card.pack(fill='x', pady=(0, 20))

        card_title = tk.Label(login_card,
                              text="Вход в систему",
                              font=("Segoe UI", 16, "bold"),
                              bg='white',
                              fg='#2d3748',
                              pady=25)
        card_title.pack()

        # Форма входа - ИСПРАВЛЕННАЯ СТРОКА
        form_frame = tk.Frame(login_card, bg='white', padx=25)
        form_frame.pack(fill='x', pady=(0, 25))

        # Email
        email_label = tk.Label(form_frame,
                               text="Email",
                               font=("Segoe UI", 10, "bold"),
                               bg='white',
                               fg='#4a5568',
                               anchor='w')
        email_label.pack(fill='x', pady=(0, 8))

        self.email_entry = ttk.Entry(form_frame,
                                     font=("Segoe UI", 11),
                                     width=30)
        self.email_entry.pack(fill='x', pady=(0, 20))

        # Пароль
        password_label = tk.Label(form_frame,
                                  text="Пароль",
                                  font=("Segoe UI", 10, "bold"),
                                  bg='white',
                                  fg='#4a5568',
                                  anchor='w')
        password_label.pack(fill='x', pady=(0, 8))

        self.password_entry = ttk.Entry(form_frame,
                                        font=("Segoe UI", 11),
                                        width=30,
                                        show="•")
        self.password_entry.pack(fill='x', pady=(0, 10))

        # Подсказка о пароле
        hint_label = tk.Label(form_frame,
                              text="💡 Для клиентов пароль не требуется",
                              font=("Segoe UI", 9),
                              bg='white',
                              fg='#718096',
                              anchor='w')
        hint_label.pack(fill='x', pady=(0, 20))

        # Кнопка входа
        login_btn = tk.Button(form_frame,
                              text="Войти в систему",
                              font=("Segoe UI", 11, "bold"),
                              bg='#4c51bf',
                              fg='white',
                              relief='flat',
                              padx=20,
                              pady=12,
                              command=self.login,
                              cursor="hand2")
        login_btn.pack(fill='x')
        login_btn.bind("<Enter>", lambda e: login_btn.config(bg='#434190'))
        login_btn.bind("<Leave>", lambda e: login_btn.config(bg='#4c51bf'))

        # Тестовые данные
        test_frame = tk.Frame(main_container, bg='#667eea')
        test_frame.pack(fill='x')

        test_title = tk.Label(test_frame,
                              text="Тестовые пользователи:",
                              font=("Segoe UI", 10, "bold"),
                              bg='#667eea',
                              fg='white')
        test_title.pack(anchor='w', pady=(0, 5))

        test_text = tk.Label(test_frame,
                             text="👨‍💼 Админ: admin@studio.com / admin123\n👤 Клиент: client@test.com / (пустой пароль)",
                             font=("Segoe UI", 9),
                             bg='#667eea',
                             fg='#e2e8f0',
                             justify='left')
        test_text.pack(anchor='w')

        self.root.bind('<Return>', lambda e: self.login())

        # Установить фокус на поле email
        self.email_entry.focus_set()

    def init_default_users(self):
        """Инициализация тестовых пользователей"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            count = cursor.fetchone()[0]

            if count == 0:
                admin_hash, admin_salt = AuthManager.hash_password("admin123")
                cursor.execute(
                    "INSERT INTO users (email, password_hash, salt, role, name) VALUES (?, ?, ?, ?, ?)",
                    ("admin@studio.com", admin_hash, admin_salt, "admin", "Администратор")
                )

                client_hash, client_salt = AuthManager.hash_password("")
                cursor.execute(
                    "INSERT INTO users (email, password_hash, salt, role, name) VALUES (?, ?, ?, ?, ?)",
                    ("client@test.com", client_hash, client_salt, "client", "Тестовый Клиент")
                )
                conn.commit()
                print("✅ Тестовые пользователи созданы")

            conn.close()
        except Exception as e:
            print(f"❌ Ошибка инициализации пользователей: {e}")

    def login(self):
        """Обработка входа"""
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        if not email:
            messagebox.showwarning("Внимание", "Пожалуйста, введите email!")
            return

        try:
            user = self.db.get_user_by_email(email)

            if user:
                user_id, user_email, stored_hash, salt, role, name = user

                if role == 'client' and (password == "" or AuthManager.verify_password(password, stored_hash, salt)):
                    messagebox.showinfo("Успех", f"Добро пожаловать, {name}!")
                    self.root.destroy()
                    self.on_login_success(user_id, role, name)
                elif role == 'admin' and password:
                    if AuthManager.verify_password(password, stored_hash, salt):
                        messagebox.showinfo("Успех", f"Добро пожаловать, {name}!")
                        self.root.destroy()
                        self.on_login_success(user_id, role, name)
                    else:
                        messagebox.showerror("Ошибка", "Неверный пароль для администратора!")
                elif role == 'admin' and not password:
                    messagebox.showerror("Ошибка", "Для входа администратора требуется пароль!")
                else:
                    messagebox.showerror("Ошибка", "Неверные данные для входа!")
            else:
                if messagebox.askyesno("Новый клиент",
                                       f"Пользователь с email {email} не найден.\nСоздать нового клиента?"):
                    try:
                        password_hash, salt = AuthManager.hash_password("")
                        client_name = email.split('@')[0]
                        user_id = self.db.create_user(email, password_hash, salt, "client", client_name)
                        self.db.add_client(client_name, email, user_id)
                        messagebox.showinfo("Успех", f"Создан новый клиент: {client_name}!")
                        self.root.destroy()
                        self.on_login_success(user_id, "client", client_name)
                    except Exception as e:
                        messagebox.showerror("Ошибка", f"Не удалось создать клиента: {str(e)}")
                else:
                    messagebox.showinfo("Отменено", "Создание клиента отменено.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка входа: {str(e)}")