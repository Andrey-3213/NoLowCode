import sqlite3
from datetime import datetime


class DatabaseManager:
    """Менеджер базы данных"""

    def __init__(self, db_file="project_manager.db"):
        self.db_file = db_file
        self.init_database()

    def get_connection(self):
        """Получить соединение с БД"""
        return sqlite3.connect(self.db_file)

    def init_database(self):
        """Инициализация структуры базы данных"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # Таблица пользователей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    role TEXT NOT NULL,
                    name TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Таблица клиентов с полем для заметок/пожеланий
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS clients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    user_id INTEGER,
                    notes TEXT DEFAULT '',
                    preferences TEXT DEFAULT '{}',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Таблица проектов - УБЕДИМСЯ, ЧТО ВСЕ ПОЛЯ ПРАВИЛЬНЫЕ
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_name TEXT NOT NULL,
                    client_id INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    progress INTEGER DEFAULT 0,
                    requirements TEXT DEFAULT '',
                    design_notes TEXT DEFAULT '',
                    dev_notes TEXT DEFAULT '',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Таблица задач/пожеланий
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS client_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_id INTEGER NOT NULL,
                    project_id INTEGER,
                    request_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    priority TEXT DEFAULT 'medium',
                    status TEXT DEFAULT 'pending',
                    assigned_to TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            conn.commit()
            conn.close()
            print("✅ База данных инициализирована успешно")
        except Exception as e:
            print(f"❌ Ошибка инициализации БД: {e}")
            raise

    # Методы для работы с пользователями
    def get_user_by_email(self, email):
        """Получить пользователя по email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, email, password_hash, salt, role, name FROM users WHERE email = ?",
            (email,)
        )
        user = cursor.fetchone()
        conn.close()
        return user

    def create_user(self, email, password_hash, salt, role, name):
        """Создать нового пользователя"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (email, password_hash, salt, role, name) VALUES (?, ?, ?, ?, ?)",
            (email, password_hash, salt, role, name)
        )
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id

    # Методы для работы с клиентами
    def get_clients(self):
        """Получить всех клиентов"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email, notes, preferences FROM clients ORDER BY name")
        clients = cursor.fetchall()
        conn.close()
        return clients

    def get_client_by_id(self, client_id):
        """Получить клиента по ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, email, notes, preferences, user_id FROM clients WHERE id = ?",
            (client_id,)
        )
        client = cursor.fetchone()
        conn.close()
        return client

    def add_client(self, name, email, user_id=None, notes=""):
        """Добавить нового клиента"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO clients (name, email, user_id, notes) VALUES (?, ?, ?, ?)",
            (name, email, user_id, notes)
        )
        client_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return client_id

    def update_client(self, client_id, name, email, notes=None, preferences=None):
        """Обновить данные клиента"""
        conn = self.get_connection()
        cursor = conn.cursor()

        if notes is not None and preferences is not None:
            cursor.execute(
                "UPDATE clients SET name = ?, email = ?, notes = ?, preferences = ? WHERE id = ?",
                (name, email, notes, preferences, client_id)
            )
        elif notes is not None:
            cursor.execute(
                "UPDATE clients SET name = ?, email = ?, notes = ? WHERE id = ?",
                (name, email, notes, client_id)
            )
        else:
            cursor.execute(
                "UPDATE clients SET name = ?, email = ? WHERE id = ?",
                (name, email, client_id)
            )

        conn.commit()
        conn.close()

    def delete_client(self, client_id):
        """Удалить клиента"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
        conn.commit()
        conn.close()

    # Методы для работы с проектами - ИСПРАВЛЕНО
    def get_projects(self):
        """Получить все проекты с информацией о клиентах"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.id, p.project_name, c.name, p.status, p.progress, 
                   p.requirements, p.design_notes, p.dev_notes, p.client_id
            FROM projects p 
            LEFT JOIN clients c ON p.client_id = c.id 
            ORDER BY p.created_at DESC
        ''')
        projects = cursor.fetchall()
        conn.close()
        return projects

    def get_client_projects(self, client_id):
        """Получить проекты конкретного клиента"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, project_name, status, progress, requirements, 
                   design_notes, dev_notes
            FROM projects 
            WHERE client_id = ?
            ORDER BY created_at DESC
        ''', (client_id,))
        projects = cursor.fetchall()
        conn.close()
        return projects

    # ИСПРАВЛЕНО: Добавлен client_id в INSERT
    def add_project(self, project_name, client_id, status, progress=0, requirements=""):
        """Добавить новый проект"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO projects (project_name, client_id, status, progress, requirements) VALUES (?, ?, ?, ?, ?)",
            (project_name, client_id, status, progress, requirements)
        )
        project_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return project_id

    def update_project(self, project_id, project_name=None, client_id=None, status=None,
                       progress=None, requirements=None, design_notes=None, dev_notes=None):
        """Обновить проект"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Получаем текущие данные
        cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        current = cursor.fetchone()

        updates = []
        values = []

        if project_name is not None:
            updates.append("project_name = ?")
            values.append(project_name)
        if client_id is not None:
            updates.append("client_id = ?")
            values.append(client_id)
        if status is not None:
            updates.append("status = ?")
            values.append(status)
        if progress is not None:
            updates.append("progress = ?")
            values.append(progress)
        if requirements is not None:
            updates.append("requirements = ?")
            values.append(requirements)
        if design_notes is not None:
            updates.append("design_notes = ?")
            values.append(design_notes)
        if dev_notes is not None:
            updates.append("dev_notes = ?")
            values.append(dev_notes)

        if updates:
            query = f"UPDATE projects SET {', '.join(updates)} WHERE id = ?"
            values.append(project_id)
            cursor.execute(query, values)

        conn.commit()
        conn.close()

    # Методы для работы с запросами клиентов
    def get_client_requests(self, client_id=None, project_id=None):
        """Получить запросы клиента"""
        conn = self.get_connection()
        cursor = conn.cursor()

        if client_id and project_id:
            cursor.execute('''
                SELECT * FROM client_requests 
                WHERE client_id = ? AND project_id = ?
                ORDER BY priority DESC, created_at DESC
            ''', (client_id, project_id))
        elif client_id:
            cursor.execute('''
                SELECT * FROM client_requests 
                WHERE client_id = ?
                ORDER BY priority DESC, created_at DESC
            ''', (client_id,))
        else:
            cursor.execute('''
                SELECT cr.*, c.name as client_name, p.project_name
                FROM client_requests cr
                LEFT JOIN clients c ON cr.client_id = c.id
                LEFT JOIN projects p ON cr.project_id = p.id
                ORDER BY cr.priority DESC, cr.created_at DESC
            ''')

        requests = cursor.fetchall()
        conn.close()
        return requests

    def add_client_request(self, client_id, project_id, request_type, title, description,
                           priority="medium", assigned_to=None):
        """Добавить новый запрос от клиента"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO client_requests 
            (client_id, project_id, request_type, title, description, priority, assigned_to)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (client_id, project_id, request_type, title, description, priority, assigned_to))

        request_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return request_id

    def update_request_status(self, request_id, status, assigned_to=None):
        """Обновить статус запроса"""
        conn = self.get_connection()
        cursor = conn.cursor()

        if assigned_to:
            cursor.execute('''
                UPDATE client_requests 
                SET status = ?, assigned_to = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            ''', (status, assigned_to, request_id))
        else:
            cursor.execute('''
                UPDATE client_requests 
                SET status = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            ''', (status, request_id))

        conn.commit()
        conn.close()