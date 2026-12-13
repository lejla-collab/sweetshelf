# SweetShelf — Каталог выпечки и десертов

Клиент-серверное веб-приложение на **FastAPI + PostgreSQL + Alembic** для учёта рецептов выпечки, десертов и их статусов отработки.

## Структура проекта
```text
sweetshelf/
├── alembic/               # Миграции базы данных (Alembic)
│   ├── versions/
│   │   └── 001_create_desserts_table.py
│   ├── env.py
│   └── script.py.mako
├── static/                # Фронтенд (HTML, CSS, JS)
│   ├── index.html
│   ├── style.css
│   └── app.js
├── alembic.ini            # Конфигурация Alembic
├── database.py            # Настройка подключения SQLAlchemy
├── main.py                # Точка входа FastAPI и REST API
├── models.py              # ORM-модель Dessert
├── schemas.py             # Pydantic-схемы и валидация ввода
├── test_main.py           # Автотесты (pytest)
├── requirements.txt       # Зависимости Python
├── .env.example           # Пример переменных окружения (без секретов)
├── .gitignore             # Исключения Git
└── PLAN.md                # План MVP и критерии приёмки
```

## Быстрый старт (локально)

### 1. Создание виртуального окружения и установка зависимостей
```bash
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Настройка переменных окружения
Скопируйте `.env.example` в `.env` и укажите строку подключения к PostgreSQL:
```bash
copy .env.example .env
```
Пример `DATABASE_URL` для Docker PostgreSQL:
```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/sweetshelf
```

### 3. Применение миграций БД
```bash
alembic upgrade head
```

### 4. Запуск веб-сервера
```bash
uvicorn main:app --reload --port 8000
```
Откройте в браузере: `http://127.0.0.1:8000`

### 5. Запуск автотестов
```bash
pytest -v
```
