import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import requests
import json
import os
import time
import re
from datetime import datetime


class OpenRouterAI:
    """Интеграция с OpenRouter API - чат с Gemma 4"""

    def __init__(self, api_key=""):
        # ВСТАВЬТЕ ВАШ API КЛЮЧ ЗДЕСЬ
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY", "")
        self.site_url = "http://localhost:8000"
        self.site_name = "AI Chat"
        self.last_request_time = 0
        self.min_request_interval = 2

    def chat(self, messages, model="google/gemma-4-31b-it:free"):
        """Отправка запроса к OpenRouter API"""

        if not self.api_key:
            return "⚠️ API ключ не указан!"

        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            wait_time = self.min_request_interval - time_since_last
            time.sleep(wait_time)

        self.last_request_time = time.time()

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",
            "X-OpenRouter-Title": "AI Chat",
        }

        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2000
        }

        try:
            response = requests.post(
                url="https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )

            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            elif response.status_code == 429:
                return "⏳ Слишком много запросов! Подождите немного."
            else:
                return f"❌ Ошибка API ({response.status_code})"

        except Exception as e:
            return f"❌ Ошибка: {str(e)}"


class AIAssistantWindow:
    """Окно AI чата с поддержкой кода"""

    def __init__(self, parent, user_role="admin"):
        self.parent = parent
        self.user_role = user_role
        self.ai = OpenRouterAI()
        self.chat_history = []
        self.is_processing = False

        self.window = tk.Toplevel(parent)
        self.window.title("🤖 AI Чат - Gemma 4")
        self.window.geometry("900x700")
        self.window.configure(bg='#e8ecf1')
        self.window.minsize(600, 500)

        self.setup_ui()
        self.check_api_status()

    def check_api_status(self):
        if self.ai.api_key:
            self.api_status.config(text="✅ API: Готов", fg='#48bb78')
        else:
            self.api_status.config(text="⚠️ API: Нет ключа", fg='#fbbf24')

    def setup_ui(self):
        # Заголовок
        header = tk.Frame(self.window, bg='#2d3748', height=50)
        header.pack(fill='x')
        header.pack_propagate(False)

        tk.Label(header, text="🤖 AI Чат - Gemma 4", font=("Segoe UI", 13, "bold"),
                 bg='#2d3748', fg='white').pack(side='left', padx=18, pady=12)

        self.api_status = tk.Label(header, text="🔄 Проверка...", font=("Segoe UI", 9),
                                   bg='#2d3748', fg='#fbbf24')
        self.api_status.pack(side='right', padx=18)

        clear_btn = tk.Button(header, text="🗑 Очистить", font=("Segoe UI", 9),
                              bg='#e53e3e', fg='white', relief='flat',
                              padx=12, cursor='hand2', command=self.clear_chat)
        clear_btn.pack(side='right', padx=(0, 10))

        # Область сообщений с прокруткой
        self.messages_container = tk.Frame(self.window, bg='#e8ecf1')
        self.messages_container.pack(fill='both', expand=True, padx=10, pady=10)

        # Canvas для прокрутки
        self.canvas = tk.Canvas(self.messages_container, bg='#e8ecf1', highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.messages_container, orient='vertical', command=self.canvas.yview)
        self.messages_frame = tk.Frame(self.canvas, bg='#e8ecf1')

        self.messages_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.messages_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side='left', fill='both', expand=True)
        self.scrollbar.pack(side='right', fill='y')
        self.canvas.bind('<Configure>', lambda e: self.canvas.itemconfig(1, width=e.width))

        # Привязка колесика мыши для прокрутки
        def on_mousewheel_win(event):
            self.canvas.yview_scroll(-1 * event.delta, "units")

        self.canvas.bind("<MouseWheel>", on_mousewheel_win)
        self.canvas.bind("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

        # Приветствие (простое, без особенностей)
        self.add_message("🤖 AI", "Здравствуйте! Я AI помощник на модели Gemma 4. Задайте любой вопрос!", is_user=False)

        # Панель ввода
        bottom = tk.Frame(self.window, bg='#ffffff')
        bottom.pack(fill='x')

        tk.Frame(bottom, bg='#e0e4e8', height=1).pack(fill='x')

        input_area = tk.Frame(bottom, bg='#ffffff', pady=12, padx=16)
        input_area.pack(fill='x')

        input_wrapper = tk.Frame(input_area, bg='#f0f2f5', relief='flat',
                                 highlightthickness=1, highlightcolor='#d9dee4',
                                 highlightbackground='#d9dee4')
        input_wrapper.pack(fill='x')

        self.message_input = tk.Text(input_wrapper, height=2, font=("Segoe UI", 11),
                                     wrap=tk.WORD, borderwidth=0, highlightthickness=0,
                                     bg='#f0f2f5', padx=14, pady=10)
        self.message_input.pack(side='left', fill='both', expand=True)

        btn_frame = tk.Frame(input_wrapper, bg='#f0f2f5')
        btn_frame.pack(side='right', padx=(0, 8))

        self.send_btn = tk.Button(btn_frame, text="➤ Отправить", font=("Segoe UI", 11, "bold"),
                                  bg='#f0f2f5', fg='#4a90d9', relief='flat',
                                  padx=15, cursor='hand2', command=self.send_message)
        self.send_btn.pack(side='left')

        self.message_input.bind('<Return>', lambda e: self.send_message())
        self.message_input.bind('<Shift-Return>', lambda e: None)
        self.message_input.focus_set()

    def add_message(self, sender, message, is_user=True):
        """Добавить сообщение в чат с поддержкой кода"""
        timestamp = datetime.now().strftime("%H:%M")

        msg_frame = tk.Frame(self.messages_frame, bg='#e8ecf1')
        msg_frame.pack(fill='x', pady=(6, 3), padx=16)

        if is_user:
            container = tk.Frame(msg_frame, bg='#e8ecf1')
            container.pack(side='right')
            bubble = tk.Frame(container, bg='#4a90d9', padx=12, pady=7)
            bubble.pack()
            label = tk.Message(bubble, text=message, font=("Segoe UI", 10),
                               bg='#4a90d9', fg='white', width=400, justify='left')
            label.pack()
            time_label = tk.Label(container, text=timestamp, font=("Segoe UI", 7),
                                  bg='#e8ecf1', fg='#9ca3af')
            time_label.pack(anchor='e', pady=(2, 0))
        else:
            container = tk.Frame(msg_frame, bg='#e8ecf1')
            container.pack(side='left')
            bubble = tk.Frame(container, bg='#ffffff', padx=12, pady=7)
            bubble.pack()

            # Проверяем наличие кода в сообщении
            code_pattern = r'```(\w*)\n([\s\S]*?)```'
            if re.search(code_pattern, message):
                parts = re.split(code_pattern, message)
                row = 0
                for i in range(0, len(parts), 3):
                    text_part = parts[i]
                    if text_part and text_part.strip():
                        label = tk.Message(bubble, text=text_part.strip(), font=("Segoe UI", 10),
                                           bg='#ffffff', fg='#1e293b', width=400, justify='left')
                        label.grid(row=row, column=0, sticky='w', pady=(0, 5))
                        row += 1

                    if i + 2 < len(parts):
                        lang = parts[i + 1] or 'code'
                        code = parts[i + 2]

                        code_frame = tk.Frame(bubble, bg='#1e1e1e', relief='flat')
                        code_frame.grid(row=row, column=0, sticky='ew', pady=(5, 5))

                        code_header = tk.Frame(code_frame, bg='#2d2d2d', height=28)
                        code_header.pack(fill='x')
                        code_header.pack_propagate(False)

                        lang_label = tk.Label(code_header, text=f"📄 {lang.upper()}", font=("Consolas", 9),
                                              bg='#2d2d2d', fg='#888888')
                        lang_label.pack(side='left', padx=8, pady=4)

                        copy_btn = tk.Button(code_header, text="📋 Копировать", font=("Segoe UI", 8),
                                             bg='#2d2d2d', fg='#4a90d9', relief='flat',
                                             cursor='hand2', command=lambda c=code: self.copy_code(c))
                        copy_btn.pack(side='right', padx=8)

                        code_text = tk.Text(code_frame, font=("Consolas", 9), bg='#1e1e1e',
                                            fg='#d4d4d4', wrap=tk.WORD, height=min(15, code.count('\n') + 2))
                        code_text.pack(fill='x', padx=8, pady=8)
                        code_text.insert("1.0", code.strip())
                        code_text.config(state='disabled')

                        row += 1
            else:
                label = tk.Message(bubble, text=message, font=("Segoe UI", 10),
                                   bg='#ffffff', fg='#1e293b', width=400, justify='left')
                label.pack()

            time_label = tk.Label(container, text=timestamp, font=("Segoe UI", 7),
                                  bg='#e8ecf1', fg='#9ca3af')
            time_label.pack(anchor='w', pady=(2, 0))

        self.messages_frame.update_idletasks()
        self.canvas.yview_moveto(1.0)

        self.chat_history.append({"role": "user" if is_user else "assistant", "content": message})

    def copy_code(self, code):
        """Копировать код в буфер обмена"""
        self.window.clipboard_clear()
        self.window.clipboard_append(code)
        messagebox.showinfo("Успех", "Код скопирован в буфер обмена!")

    def send_message(self):
        if self.is_processing:
            return

        message = self.message_input.get("1.0", tk.END).strip()
        if not message:
            return

        self.is_processing = True
        self.send_btn.config(state='disabled')
        self.message_input.config(state='disabled')

        self.add_message("👤 Вы", message, is_user=True)
        self.message_input.delete("1.0", tk.END)
        self.add_message("🤖 AI", "✍️ Печатает...", is_user=False)

        thread = threading.Thread(target=self._get_ai_response, args=(message,))
        thread.daemon = True
        thread.start()

    def _get_local_response(self, message):
        msg_lower = message.lower()
        responses = {
            "привет": "Привет! Рад вас видеть! Чем могу помочь?",
            "как дела": "У меня всё отлично! А как ваши дела?",
            "спасибо": "Пожалуйста! Обращайтесь ещё!",
            "пока": "До свидания! Буду рад помочь снова!",
        }
        for key, response in responses.items():
            if key in msg_lower:
                return response
        return None

    def _get_ai_response(self, message):
        local_response = self._get_local_response(message)
        if local_response:
            time.sleep(0.5)
            self.window.after(0, lambda: self._update_response(local_response))
            return

        messages = [
            {"role": "system",
             "content": "Ты - полезный AI помощник. Если ты генерируешь код, оформляй его в формате ```язык\\nкод```. Отвечай на русском языке."}
        ]
        for msg in self.chat_history[-10:]:
            messages.append(msg)

        model = "google/gemma-4-31b-it:free"
        response = self.ai.chat(messages, model)
        self.window.after(0, lambda: self._update_response(response))

    def _update_response(self, response):
        for widget in self.messages_frame.winfo_children()[-1:]:
            widget.destroy()
        self.chat_history.pop()
        self.add_message("🤖 AI", response, is_user=False)

        self.is_processing = False
        self.send_btn.config(state='normal')
        self.message_input.config(state='normal')
        self.message_input.focus_set()

    def clear_chat(self):
        if self.is_processing:
            messagebox.showwarning("Внимание", "Подождите, AI отвечает...")
            return

        if messagebox.askyesno("Очистка", "Очистить всю историю чата?"):
            for widget in self.messages_frame.winfo_children():
                widget.destroy()
            self.chat_history = []
            self.add_message("🤖 AI", "История чата очищена. Задайте новый вопрос!", is_user=False)


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    app = AIAssistantWindow(root)
    root.mainloop()