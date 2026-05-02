"""Main routes: home, catalog, event details, cart."""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import current_user
from sqlalchemy import or_
from app.models import Event, Category, Venue, Review, Ticket, Order, OrderItem
from app.extensions import db
from datetime import datetime

main_bp = Blueprint("main", __name__)


def get_cart():
    """Get cart from session."""
    return session.get("cart", {})


def save_cart(cart):
    """Save cart to session."""
    session["cart"] = cart
    session.modified = True


def cart_total():
    """Calculate total items in cart."""
    return sum(item["quantity"] for item in get_cart().values())


@main_bp.route("/")
def index():
    """Home page with hero section and featured events."""
    featured_events = (
        Event.query.filter_by(is_active=True)
        .order_by(Event.date.asc())
        .limit(8)
        .all()
    )
    categories = Category.query.order_by(Category.name).all()
    return render_template(
        "main/index.html",
        featured_events=featured_events,
        categories=categories,
    )


@main_bp.route("/catalog")
def catalog():
    """Event catalog with filtering, sorting, and pagination."""
    query = Event.query.filter_by(is_active=True)

    # Filter by category
    category_id = request.args.get("category", type=int)
    if category_id:
        query = query.filter_by(category_id=category_id)

    # Filter by city
    city = request.args.get("city", "").strip()
    if city:
        query = query.join(Venue).filter(Venue.city.ilike(f"%{city}%"))

    # Filter by date range
    date_from = request.args.get("date_from", "").strip()
    date_to = request.args.get("date_to", "").strip()
    if date_from:
        try:
            query = query.filter(Event.date >= datetime.strptime(date_from, "%Y-%m-%d"))
        except ValueError:
            pass
    if date_to:
        try:
            query = query.filter(Event.date <= datetime.strptime(date_to, "%Y-%m-%d"))
        except ValueError:
            pass

    # Filter by price range
    price_min = request.args.get("price_min", type=float)
    price_max = request.args.get("price_max", type=float)
    if price_min is not None:
        query = query.filter(Event.price >= price_min)
    if price_max is not None:
        query = query.filter(Event.price <= price_max)

    # Search by title
    search = request.args.get("q", "").strip()
    if search:
        query = query.filter(Event.title.ilike(f"%{search}%"))

    # Sorting
    sort = request.args.get("sort", "date_asc")
    if sort == "date_asc":
        query = query.order_by(Event.date.asc())
    elif sort == "date_desc":
        query = query.order_by(Event.date.desc())
    elif sort == "price_asc":
        query = query.order_by(Event.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Event.price.desc())
    elif sort == "title":
        query = query.order_by(Event.title.asc())

    # Pagination
    page = request.args.get("page", 1, type=int)
    pagination = query.paginate(page=page, per_page=12, error_out=False)

    categories = Category.query.order_by(Category.name).all()
    # Get unique cities for filter dropdown
    cities = db.session.query(Venue.city).distinct().order_by(Venue.city).all()
    cities = [c[0] for c in cities]

    return render_template(
        "main/catalog.html",
        events=pagination.items,
        pagination=pagination,
        categories=categories,
        cities=cities,
        filters={
            "category": category_id,
            "city": city,
            "date_from": date_from,
            "date_to": date_to,
            "price_min": price_min,
            "price_max": price_max,
            "q": search,
            "sort": sort,
        },
    )


@main_bp.route("/event/<int:event_id>")
def event_detail(event_id):
    """Event detail page with reviews and ticket purchase option."""
    event = db.session.get(Event, event_id)
    if event is None:
        flash("Event not found.", "danger")
        return redirect(url_for("main.catalog"))

    reviews = (
        Review.query.filter_by(event_id=event_id, is_deleted=False)
        .order_by(Review.created_at.desc())
        .all()
    )

    # Check if current user has purchased this event (can review)
    can_review = False
    if current_user.is_authenticated:
        has_purchased = (
            db.session.query(Event)
            .join(Event.tickets)
            .filter(Event.id == event_id, Ticket.user_id == current_user.id)
            .first()
        )
        if has_purchased:
            can_review = True

    related_events = (
        Event.query.filter_by(
            category_id=event.category_id, is_active=True
        )
        .filter(Event.id != event.id)
        .limit(4)
        .all()
    )

    return render_template(
        "main/event.html",
        event=event,
        reviews=reviews,
        can_review=can_review,
        related_events=related_events,
    )


@main_bp.route("/cart")
def cart():
    """Shopping cart page."""
    cart = get_cart()
    cart_items = []
    total = 0

    for event_id_str, item in cart.items():
        event_id = int(event_id_str)
        event = db.session.get(Event, event_id)
        if event:
            item_total = item["quantity"] * event.price
            cart_items.append(
                {
                    "event": event,
                    "quantity": item["quantity"],
                    "total": item_total,
                }
            )
            total += item_total

    return render_template(
        "main/cart.html", cart_items=cart_items, total=total
    )


@main_bp.route("/cart/add", methods=["POST"])
def cart_add():
    """Add tickets to cart."""
    event_id = request.form.get("event_id", type=int)
    quantity = request.form.get("quantity", 1, type=int)

    if not event_id or quantity < 1:
        flash("Invalid request.", "danger")
        return redirect(url_for("main.catalog"))

    event = db.session.get(Event, event_id)
    if not event or not event.is_active:
        flash("Event not available.", "danger")
        return redirect(url_for("main.catalog"))

    if quantity > event.available_tickets:
        flash(
            f"Only {event.available_tickets} tickets available.",
            "warning",
        )
        return redirect(url_for("main.event_detail", event_id=event_id))

    cart = get_cart()
    event_id_str = str(event_id)
    if event_id_str in cart:
        cart[event_id_str]["quantity"] += quantity
    else:
        cart[event_id_str] = {"quantity": quantity}

    save_cart(cart)
    flash(f"{quantity} ticket(s) added to cart!", "success")
    return redirect(request.referrer or url_for("main.cart"))


@main_bp.route("/cart/remove", methods=["POST"])
def cart_remove():
    """Remove item from cart."""
    event_id = request.form.get("event_id", type=int)
    if event_id:
        cart = get_cart()
        cart.pop(str(event_id), None)
        save_cart(cart)
        flash("Item removed from cart.", "info")
    return redirect(url_for("main.cart"))


@main_bp.route("/cart/checkout", methods=["POST"])
def cart_checkout():
    """Process checkout (demo payment)."""
    if not current_user.is_authenticated:
        flash("Please log in to complete your purchase.", "warning")
        return redirect(url_for("auth.login"))

    if current_user.is_blocked:
        flash("Your account has been blocked.", "danger")
        return redirect(url_for("main.index"))

    cart = get_cart()
    if not cart:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("main.catalog"))

    try:
        total_amount = 0
        order_items_data = []

        # Validate and calculate total
        for event_id_str, item in cart.items():
            event = db.session.get(Event, int(event_id_str))
            if not event or not event.is_active:
                flash(f"Event '{event.title}' is no longer available.", "danger")
                return redirect(url_for("main.cart"))
            if item["quantity"] > event.available_tickets:
                flash(
                    f"Not enough tickets for '{event.title}'.",
                    "danger",
                )
                return redirect(url_for("main.cart"))
            total_amount += item["quantity"] * event.price
            order_items_data.append((event, item["quantity"]))

        # Create order
        order = Order(
            user_id=current_user.id,
            total_amount=total_amount,
            status="completed",
        )
        db.session.add(order)
        db.session.flush()

        # Create order items and tickets
        for event, quantity in order_items_data:
            order_item = OrderItem(
                order_id=order.id,
                event_id=event.id,
                quantity=quantity,
                price_per_ticket=event.price,
                total_price=quantity * event.price,
            )
            db.session.add(order_item)
            db.session.flush()

            # Generate tickets
            for i in range(1, quantity + 1):
                ticket = Ticket(
                    order_item_id=order_item.id,
                    user_id=current_user.id,
                    event_id=event.id,
                    seat_number=f"{event.venue.name[:3].upper()}-{i}",
                )
                db.session.add(ticket)

            # Update available tickets
            event.available_tickets -= quantity

        db.session.commit()

        # Clear cart
        session.pop("cart", None)
        flash("Order completed! Check your tickets in your profile.", "success")

    except Exception:
        db.session.rollback()
        flash("An error occurred during checkout. Please try again.", "danger")

    return redirect(url_for("user.dashboard"))
