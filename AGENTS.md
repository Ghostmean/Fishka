# AGENTS.md

## Project

**Фишка** — Flask веб-приложение для покупки билетов на мероприятия.
Стек: Python 3, Flask (App Factory + Blueprints), SQLAlchemy ORM, Jinja2, Flask-WTF, Flask-Login, Tailwind CSS (CDN), SQLite.

## Setup

```bash
python -m venv venv
venv\Scripts\activate       # Windows / source venv/bin/activate macOS
pip install -r requirements.txt
python seed.py              # Создаёт БД + демо-данные
python run.py               # Запуск → http://localhost:5000
```

Демо-учётки: `admin/admin123` (админ), `egor/user123` (пользователь).

## Developer Commands

| Команда | Описание |
|---|---|
| `python run.py` | Запуск dev-сервера |
| `python seed.py` | Пересоздать БД с демо-данными |
| `set FLASK_APP=run.py && flask run` | Альтернативный запуск |

## Architecture

- **App factory** в `app/__init__.py` — `create_app()`
- **Blueprints:** main, auth, user, admin, api
- **9 моделей:** User, Category, Venue, Event, Order, OrderItem, Ticket, Review
- **41 эндпоинт**, 20 Jinja2 шаблонов с наследованием от `base.html`
- **REST API** на `/api/*` — GET/POST/PUT/DELETE с JSON
- **CSRF** через Flask-WTF, **роли** user/admin через `@admin_required`

## Conventions

- PEP 8: snake_case функции/переменные, CamelCase классы
- Все формы через Flask-WTF с `form.hidden_tag()` → CSRF
- Шаблоны: `{% block content %}`, `{% block title %}`, `{% block extra_css/js %}`
- Flash-сообщения с категориями: success, danger, warning, info
- Статика: `url_for('static', filename='...')`
- Tailwind CDN + кастомные стили в `app/static/css/style.css`
