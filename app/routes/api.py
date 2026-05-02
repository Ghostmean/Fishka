"""REST API endpoints for Fishka application."""

from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_login import current_user, login_required
from app.extensions import db
from app.models import Event, Category, Review, Order, User, Ticket, Venue
from functools import wraps

api_bp = Blueprint("api", __name__)


def admin_required_json(f):
    """Decorator for API routes requiring admin access."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)

    return decorated_function


def serialize_event(event):
    """Serialize an Event object to JSON-compatible dict."""
    return {
        "id": event.id,
        "title": event.title,
        "description": event.description,
        "category": event.category.name if event.category else None,
        "venue": event.venue.name if event.venue else None,
        "city": event.venue.city if event.venue else None,
        "date": event.date.isoformat() if event.date else None,
        "price": event.price,
        "available_tickets": event.available_tickets,
        "total_tickets": event.total_tickets,
        "image_url": event.image_url,
        "is_active": event.is_active,
        "avg_rating": event.avg_rating(),
        "created_at": event.created_at.isoformat() if event.created_at else None,
    }


def serialize_review(review):
    """Serialize a Review object to JSON."""
    return {
        "id": review.id,
        "user": review.user.username if review.user else None,
        "event_id": review.event_id,
        "rating": review.rating,
        "comment": review.comment,
        "created_at": review.created_at.isoformat() if review.created_at else None,
    }


def serialize_order(order):
    """Serialize an Order object to JSON."""
    items = []
    for item in order.items:
        items.append(
            {
                "event_id": item.event_id,
                "event_title": item.event.title if item.event else None,
                "quantity": item.quantity,
                "price_per_ticket": item.price_per_ticket,
                "total_price": item.total_price,
            }
        )
    return {
        "id": order.id,
        "user_id": order.user_id,
        "total_amount": order.total_amount,
        "status": order.status,
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "items": items,
    }


# --- Event endpoints ---


@api_bp.route("/events", methods=["GET"])
def get_events():
    """GET /api/events — List events with optional filters."""
    query = Event.query.filter_by(is_active=True)

    # Filter by category
    category = request.args.get("category")
    if category:
        query = query.join(Category).filter(Category.slug == category)

    # Filter by city
    city = request.args.get("city")
    if city:
        query = query.join(Venue).filter(Venue.city == city)

    # Filter by date range
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    if date_from:
        try:
            query = query.filter(Event.date >= datetime.fromisoformat(date_from))
        except ValueError:
            return jsonify({"error": "Invalid date_from format (ISO 8601)"}), 400
    if date_to:
        try:
            query = query.filter(Event.date <= datetime.fromisoformat(date_to))
        except ValueError:
            return jsonify({"error": "Invalid date_to format (ISO 8601)"}), 400

    # Price range
    price_min = request.args.get("price_min", type=float)
    price_max = request.args.get("price_max", type=float)
    if price_min is not None:
        query = query.filter(Event.price >= price_min)
    if price_max is not None:
        query = query.filter(Event.price <= price_max)

    # Pagination
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    per_page = min(per_page, 100)  # Cap at 100

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify(
        {
            "events": [serialize_event(e) for e in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
        }
    )


@api_bp.route("/events/<int:event_id>", methods=["GET"])
def get_event(event_id):
    """GET /api/events/<id> — Get single event details."""
    event = db.session.get(Event, event_id)
    if not event:
        return jsonify({"error": "Event not found"}), 404
    return jsonify(serialize_event(event))


@api_bp.route("/events", methods=["POST"])
@login_required
@admin_required_json
def create_event_api():
    """POST /api/events — Create a new event (admin only)."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "JSON body required"}), 400

    required = ["title", "description", "category_id", "venue_id", "date", "price"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    try:
        event_date = datetime.fromisoformat(data["date"])
    except ValueError:
        return jsonify({"error": "Invalid date format (ISO 8601 required)"}), 400

    category = db.session.get(Category, data["category_id"])
    if not category:
        return jsonify({"error": "Category not found"}), 404

    venue = db.session.get(Venue, data["venue_id"])
    if not venue:
        return jsonify({"error": "Venue not found"}), 404

    total_tickets = data.get("total_tickets", 100)
    event = Event(
        title=data["title"],
        description=data["description"],
        category_id=data["category_id"],
        venue_id=data["venue_id"],
        date=event_date,
        price=float(data["price"]),
        total_tickets=total_tickets,
        available_tickets=total_tickets,
        image_url=data.get("image_url"),
    )
    db.session.add(event)
    db.session.commit()

    return jsonify({"message": "Event created", "event": serialize_event(event)}), 201


@api_bp.route("/events/<int:event_id>", methods=["PUT"])
@login_required
@admin_required_json
def update_event_api(event_id):
    """PUT /api/events/<id> — Update an event (admin only)."""
    event = db.session.get(Event, event_id)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "JSON body required"}), 400

    if "title" in data:
        event.title = data["title"]
    if "description" in data:
        event.description = data["description"]
    if "category_id" in data:
        category = db.session.get(Category, data["category_id"])
        if not category:
            return jsonify({"error": "Category not found"}), 404
        event.category_id = data["category_id"]
    if "venue_id" in data:
        venue = db.session.get(Venue, data["venue_id"])
        if not venue:
            return jsonify({"error": "Venue not found"}), 404
        event.venue_id = data["venue_id"]
    if "date" in data:
        try:
            event.date = datetime.fromisoformat(data["date"])
        except ValueError:
            return jsonify({"error": "Invalid date format"}), 400
    if "price" in data:
        event.price = float(data["price"])
    if "total_tickets" in data:
        diff = data["total_tickets"] - event.total_tickets
        event.available_tickets = max(0, event.available_tickets + diff)
        event.total_tickets = data["total_tickets"]
    if "is_active" in data:
        event.is_active = data["is_active"]
    if "image_url" in data:
        event.image_url = data["image_url"]

    db.session.commit()
    return jsonify({"message": "Event updated", "event": serialize_event(event)})


@api_bp.route("/events/<int:event_id>", methods=["DELETE"])
@login_required
@admin_required_json
def delete_event_api(event_id):
    """DELETE /api/events/<id> — Delete an event (admin only)."""
    event = db.session.get(Event, event_id)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    db.session.delete(event)
    db.session.commit()
    return jsonify({"message": "Event deleted"})


# --- Category endpoints ---


@api_bp.route("/categories", methods=["GET"])
def get_categories():
    """GET /api/categories — List all categories."""
    categories = Category.query.order_by(Category.name).all()
    return jsonify(
        {
            "categories": [
                {"id": c.id, "name": c.name, "slug": c.slug, "description": c.description}
                for c in categories
            ]
        }
    )


# --- Review endpoints ---


@api_bp.route("/reviews", methods=["GET"])
def get_reviews():
    """GET /api/reviews — List reviews with optional filters."""
    query = Review.query.filter_by(is_deleted=False)

    event_id = request.args.get("event_id", type=int)
    if event_id:
        query = query.filter_by(event_id=event_id)

    min_rating = request.args.get("min_rating", type=int)
    if min_rating:
        query = query.filter(Review.rating >= min_rating)

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    pagination = query.order_by(Review.created_at.desc()).paginate(
        page=page, per_page=min(per_page, 100), error_out=False
    )

    return jsonify(
        {
            "reviews": [serialize_review(r) for r in pagination.items],
            "total": pagination.total,
            "page": pagination.page,
            "pages": pagination.pages,
        }
    )


@api_bp.route("/reviews", methods=["POST"])
@login_required
def create_review_api():
    """POST /api/reviews — Create a review (authenticated users only)."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "JSON body required"}), 400

    if "event_id" not in data or "rating" not in data:
        return jsonify({"error": "event_id and rating are required"}), 400

    if not (1 <= data["rating"] <= 5):
        return jsonify({"error": "Rating must be between 1 and 5"}), 400

    # Check if user purchased the event
    has_ticket = (
        db.session.query(Ticket)
        .filter_by(user_id=current_user.id, event_id=data["event_id"])
        .first()
    )
    if not has_ticket:
        return jsonify({"error": "You can only review events you purchased"}), 403

    # Check for existing review
    existing = Review.query.filter_by(
        user_id=current_user.id, event_id=data["event_id"], is_deleted=False
    ).first()
    if existing:
        return jsonify({"error": "You already reviewed this event"}), 400

    review = Review(
        user_id=current_user.id,
        event_id=data["event_id"],
        rating=data["rating"],
        comment=data.get("comment", ""),
    )
    db.session.add(review)
    db.session.commit()

    return jsonify({"message": "Review created", "review": serialize_review(review)}), 201


# --- Order endpoints ---


@api_bp.route("/orders", methods=["GET"])
@login_required
def get_orders():
    """GET /api/orders — Get current user's orders."""
    orders = (
        Order.query.filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return jsonify({"orders": [serialize_order(o) for o in orders]})
