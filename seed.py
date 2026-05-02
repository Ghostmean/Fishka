# Seed script — populates the database with initial data for Fishka

from app import create_app
from app.extensions import db
from app.models import User, Category, Venue, Event, Review
from datetime import datetime, timedelta
import random


def seed():
    """Populate database with sample data."""
    app = create_app()
    with app.app_context():
        # Drop and recreate all tables
        db.drop_all()
        db.create_all()

        # --- Users ---
        admin = User(username="admin", email="admin@fishka.ru", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)

        admin2 = User(username="admin2", email="admin2@fishka.ru", role="admin")
        admin2.set_password("admin123")
        db.session.add(admin2)

        users_data = [
            ("egor", "egor@fishka.ru"),
            ("daniil", "daniil@fishka.ru"),
            ("andrey", "andrey@fishka.ru"),
            ("maria", "maria@fishka.ru"),
            ("alex", "alex@fishka.ru"),
        ]
        for username, email in users_data:
            user = User(username=username, email=email, role="user")
            user.set_password("user123")
            db.session.add(user)

        db.session.commit()

        # --- Categories ---
        categories_data = [
            ("Концерты", "concerts", "Живые музыкальные выступления"),
            ("Театр", "theater", "Театральные постановки и спектакли"),
            ("Спорт", "sports", "Спортивные мероприятия"),
            ("Выставки", "exhibitions", "Художественные и научные выставки"),
            ("Кино", "cinema", "Кинопоказы и премьеры"),
            ("Стендап", "standup", "Стендап-шоу и комедии"),
        ]
        for name, slug, desc in categories_data:
            db.session.add(Category(name=name, slug=slug, description=desc))

        db.session.commit()

        # --- Venues ---
        venues_data = [
            ("Крокус Сити Холл", "Московская обл., Красногорск", "Москва", 6000),
            ("Большой театр", "Театральная пл., 1", "Москва", 1700),
            ("Ледовый дворец", "Пятилеток, 1", "Санкт-Петербург", 12300),
            ("Гостиный двор", "Красная пл., 3", "Москва", 500),
            ("Москва-Сити", "Пресненская наб., 12", "Москва", 2000),
            ("ДК Ленсовета", "Каменноостровский пр., 42", "Санкт-Петербург", 800),
        ]
        for name, address, city, cap in venues_data:
            db.session.add(Venue(name=name, address=address, city=city, capacity=cap))

        db.session.commit()

        # --- Events ---
        events_data = [
            ("Концерт Imagine Dragons", "Грандиозный концерт мировой рок-группы Imagine Dragons в рамках мирового тура. Вас ждут все хиты группы, потрясающие спецэффекты и незабываемая атмосфера.", 1, 1, datetime.now() + timedelta(days=30), 4500.0, 5000),
            ("Лебединое озеро", "Классический балет П.И. Чайковского в исполнении ведущих солистов Большого театра.", 2, 2, datetime.now() + timedelta(days=15), 3000.0, 800),
            ("СКА — ЦСКА", "Матч регулярного чемпионата КХЛ. Принципиальное противостояние двух грандов российского хоккея.", 3, 3, datetime.now() + timedelta(days=7), 1500.0, 10000),
            ("Выставка Импрессионистов", "Уникальная коллекция работ Моне, Ренуара и Дега впервые в России. Более 150 экспонатов.", 4, 4, datetime.now() + timedelta(days=45), 800.0, 300),
            ("Премьера фильма «Дюна 3»", "Первый показ третьей части эпической саги Дени Вильнёва с участием создателей.", 5, 5, datetime.now() + timedelta(days=60), 600.0, 1500),
            ("Стендап: Алексей Щербаков", "Большой сольный стендап-концерт одного из самых популярных комиков России.", 6, 1, datetime.now() + timedelta(days=10), 2000.0, 3000),
            ("Концерт Басты", "Юбилейный концерт Басты. Все хиты и новые треки в живом исполнении.", 1, 3, datetime.now() + timedelta(days=20), 3500.0, 8000),
            ("Щелкунчик", "Новогодний балет для всей семьи. Волшебная история с роскошными декорациями.", 2, 6, datetime.now() + timedelta(days=90), 2500.0, 600),
            ("Финал Кубка России", "Финальный матч Кубка России по футболу. Главное событие футбольного сезона.", 3, 4, datetime.now() + timedelta(days=120), 5000.0, 50000),
            ("Van Gogh. Ожившие полотна", "Мультимедийная выставка, где картины Ван Гога оживают с помощью проекций и музыки.", 4, 5, datetime.now() + timedelta(days=5), 1200.0, 200),
            ("Ночь комедии", "Открытый микрофон с участием лучших стендап-комиков города. 5 часов смеха!", 6, 2, datetime.now() + timedelta(days=3), 900.0, 400),
            ("Мюзикл «Призрак Оперы»", "Легендарный мюзикл Эндрю Ллойда Уэббера в российской постановке.", 2, 1, datetime.now() + timedelta(days=50), 4000.0, 4000),
        ]

        for title, desc, cat_id, ven_id, date, price, tickets in events_data:
            event = Event(
                title=title,
                description=desc,
                category_id=cat_id,
                venue_id=ven_id,
                date=date,
                price=price,
                total_tickets=tickets,
                available_tickets=tickets,
            )
            db.session.add(event)

        db.session.commit()

        # --- Reviews ---
        reviews_data = [
            (1, 1, 5, "Невероятный концерт! Atmosphere была потрясающая. Рекомендую всем!"),
            (1, 2, 4, "Отличное выступление, но звук мог быть лучше."),
            (2, 3, 5, "Балет просто завораживает. Большой театр — это всегда высший класс."),
            (3, 1, 3, "Интересный матч, но ожидал большего от атаки."),
            (4, 4, 5, "Потрясающая выставка. Каждый экспонат — шедевр."),
            (6, 5, 4, "Очень смешно! Билет того стоил."),
            (7, 1, 5, "Баста — огонь! Живой звук, энергетика на максимум."),
        ]
        for event_id, user_idx, rating, comment in reviews_data:
            review = Review(
                user_id=user_idx + 1,  # users start at id=3 (after 2 admins)
                event_id=event_id,
                rating=rating,
                comment=comment,
            )
            db.session.add(review)

        db.session.commit()

        print("Database seeded successfully!")
        print(f"Users: {User.query.count()}")
        print(f"Categories: {Category.query.count()}")
        print(f"Venues: {Venue.query.count()}")
        print(f"Events: {Event.query.count()}")
        print(f"Reviews: {Review.query.count()}")
        print("\nAdmin credentials: admin / admin123")
        print("User credentials: egor / user123")


if __name__ == "__main__":
    seed()
