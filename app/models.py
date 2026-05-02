"""Database models for Fishka ticket booking platform."""

from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db, login_manager


class User(UserMixin, db.Model):
    """User model with authentication and role-based access."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default="user", nullable=False)  # user, admin
    avatar_url = db.Column(db.String(256), default=None)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_blocked = db.Column(db.Boolean, default=False)

    # Relationships
    orders = db.relationship("Order", backref="user", lazy="dynamic")
    reviews = db.relationship("Review", backref="user", lazy="dynamic")
    tickets = db.relationship("Ticket", backref="user", lazy="dynamic")

    def set_password(self, password):
        """Hash and store the user password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        """Check if user has admin role."""
        return self.role == "admin"

    def __repr__(self):
        return f"<User {self.username}>"


class Category(db.Model):
    """Event category (concert, theater, sport, etc.)."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    slug = db.Column(db.String(64), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, default="")

    # Relationships
    events = db.relationship("Event", backref="category", lazy="dynamic")

    def __repr__(self):
        return f"<Category {self.name}>"


class Venue(db.Model):
    """Event venue/location."""

    __tablename__ = "venues"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    address = db.Column(db.String(256), nullable=False)
    city = db.Column(db.String(64), nullable=False, index=True)
    capacity = db.Column(db.Integer, default=0)

    # Relationships
    events = db.relationship("Event", backref="venue", lazy="dynamic")

    def __repr__(self):
        return f"<Venue {self.name}>"


class Event(db.Model):
    """Event that users can buy tickets for."""

    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(256), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    venue_id = db.Column(db.Integer, db.ForeignKey("venues.id"), nullable=False)
    date = db.Column(db.DateTime, nullable=False, index=True)
    price = db.Column(db.Float, nullable=False)
    total_tickets = db.Column(db.Integer, default=100)
    available_tickets = db.Column(db.Integer, default=100)
    image_url = db.Column(db.String(256), default=None)
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    tickets = db.relationship("Ticket", backref="event", lazy="dynamic")
    reviews = db.relationship("Review", backref="event", lazy="dynamic")
    order_items = db.relationship("OrderItem", backref="event", lazy="dynamic")

    def avg_rating(self):
        """Calculate average rating from approved reviews."""
        reviews = self.reviews.filter_by(is_deleted=False).all()
        if not reviews:
            return 0
        return round(sum(r.rating for r in reviews) / len(reviews), 1)

    def __repr__(self):
        return f"<Event {self.title}>"


class Order(db.Model):
    """User order containing ticket purchases."""

    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="pending")  # pending, completed, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    items = db.relationship("OrderItem", backref="order", lazy="joined")

    def __repr__(self):
        return f"<Order {self.id} - {self.status}>"


class OrderItem(db.Model):
    """Individual item within an order."""

    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price_per_ticket = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)

    # Relationships
    tickets = db.relationship("Ticket", backref="order_item", lazy="dynamic")

    def __repr__(self):
        return f"<OrderItem {self.id}>"


class Ticket(db.Model):
    """Individual ticket purchased by a user."""

    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True)
    order_item_id = db.Column(db.Integer, db.ForeignKey("order_items.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False, index=True)
    seat_number = db.Column(db.String(16), nullable=False)
    is_used = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Ticket {self.id} - {self.seat_number}>"


class Review(db.Model):
    """User review and rating for an event."""

    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False, index=True)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_deleted = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<Review {self.id} - rating:{self.rating}>"


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login."""
    return db.session.get(User, int(user_id))
