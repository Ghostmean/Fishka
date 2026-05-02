# Фишка — Интерактивная платформа для покупки билетов

Веб-приложение для покупки билетов на культурные и развлекательные мероприятия (концерты, театры, спортивные события, выставки, кино и т.д.).

## Команда

- Моор Егор
- Ярослав Даниил
- Зырянов Андрей

**Группа:** 02271-ДБ

## Технологии

- **Backend:** Python 3, Flask (Application Factory, Blueprints)
- **Database:** SQLite + SQLAlchemy ORM
- **Templates:** Jinja2 (наследование, макросы, фильтры)
- **Forms:** Flask-WTF с CSRF-защитой и серверной валидацией
- **Auth:** Flask-Login (регистрация, вход, роли user/admin)
- **Frontend:** Tailwind CSS (CDN), кастомные стили
- **Fonts:** Manrope, Cabin, Instrument Serif, Inter (Google Fonts)
- **Migrations:** Flask-Migrate

## Установка и запуск

### 1. Создание виртуального окружения

```bash
python -m venv venv
```

### 2. Активация

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Инициализация базы данных

```bash
python seed.py
```

Это создаёт таблицы и заполняет демо-данными:
- 2 админа (admin / admin123)
- 5 пользователей (egor / user123)
- 6 категорий
- 6 площадок
- 12 мероприятий
- 7 отзывов

### 5. Запуск приложения

```bash
python run.py
```

Или через Flask CLI:

```bash
set FLASK_APP=run.py
flask run
```

Приложение будет доступно по адресу: `http://localhost:5000`

## Структура проекта

```
├── run.py                    # Точка входа
├── requirements.txt          # Зависимости
├── seed.py                   # Начальные данные
├── .gitignore
├── app/
│   ├── __init__.py           # Application factory
│   ├── config.py             # Config (dev/test/prod)
│   ├── extensions.py         # db, login_manager, migrate, csrf
│   ├── models.py             # 9 моделей БД
│   ├── forms.py              # Flask-WTF формы
│   ├── routes/
│   │   ├── main.py           # Главная, каталог, мероприятие, корзина
│   │   ├── auth.py           # Регистрация, вход, выход
│   │   ├── user.py           # Личный кабинет
│   │   ├── admin.py          # Админ-панель
│   │   └── api.py            # REST API
│   ├── templates/            # Jinja2 шаблоны (20+)
│   └── static/               # CSS, JS
└── migrations/               # Flask-Migrate
```

## Функционал

### Для всех пользователей
- Просмотр каталога мероприятий
- Поиск и фильтрация (по дате, категории, цене, городу)
- Чтение отзывов
- Пагинация списка мероприятий

### Для авторизованных пользователей
- Покупка билетов (выбор количества, демо-оплата)
- Добавление отзыва и оценки (только при наличии билета)
- Редактирование и удаление своих отзывов
- Личный кабинет с историей покупок и билетами
- Смена пароля и аватара

### Для администраторов
- CRUD операций с мероприятиями
- Просмотр всех заказов
- Удаление отзывов (модерация)
- Блокировка/разблокировка пользователей

## REST API

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| GET | `/api/events` | Список мероприятий |
| GET | `/api/events/<id>` | Детали мероприятия |
| POST | `/api/events` | Создать мероприятие (admin) |
| PUT | `/api/events/<id>` | Обновить мероприятие (admin) |
| DELETE | `/api/events/<id>` | Удалить мероприятие (admin) |
| GET | `/api/categories` | Список категорий |
| GET | `/api/reviews` | Отзывы с фильтрацией |
| POST | `/api/reviews` | Создать отзыв |
| GET | `/api/orders` | Мои заказы |

## Безопасность

- Хеширование паролей (Werkzeug)
- CSRF-защита всех форм
- Защита от SQL-инъекций через ORM
- Ролевой доступ (@login_required, @admin_required)
- Валидация данных на сервере

## Дизайн

- **Основной цвет:** Purple `#7b39fc`
- **Тёмный цвет:** Dark Purple `#2b2344`
- **Видео-фон:** autoplay, loop, muted
- **Шрифты:** Manrope, Cabin, Instrument Serif, Inter
- **Адаптивный дизайн** (мобильные, планшеты, десктоп)
