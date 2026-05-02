"""Admin routes: CRUD events, manage users, moderate reviews."""

from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Event, User, Review, Order, Category, Venue
from app.forms import EventForm

admin_bp = Blueprint("admin", __name__)


def admin_required(f):
    """Decorator to ensure only admins can access the route."""
    from functools import wraps

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)

    return decorated_function


@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    """Admin dashboard with statistics."""
    total_events = Event.query.count()
    total_users = User.query.filter_by(role="user").count()
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0
    recent_orders = (
        Order.query.order_by(Order.created_at.desc()).limit(10).all()
    )

    return render_template(
        "admin/dashboard.html",
        total_events=total_events,
        total_users=total_users,
        total_orders=total_orders,
        total_revenue=total_revenue,
        recent_orders=recent_orders,
    )


@admin_bp.route("/events")
@login_required
@admin_required
def events():
    """List all events for management."""
    page = request.args.get("page", 1, type=int)
    pagination = Event.query.order_by(Event.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template(
        "admin/events.html", pagination=pagination, events=pagination.items
    )


@admin_bp.route("/events/create", methods=["GET", "POST"])
@login_required
@admin_required
def create_event():
    """Create a new event."""
    form = EventForm()
    if form.validate_on_submit():
        event = Event(
            title=form.title.data,
            description=form.description.data,
            category_id=form.category_id.data,
            venue_id=form.venue_id.data,
            date=form.date.data,
            price=form.price.data,
            total_tickets=form.total_tickets.data,
            available_tickets=form.total_tickets.data,
            image_url=form.image_url.data or None,
        )
        db.session.add(event)
        db.session.commit()
        flash("Event created successfully!", "success")
        return redirect(url_for("admin.events"))

    return render_template("admin/event_edit.html", form=form, event=None)


@admin_bp.route("/events/<int:event_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_event(event_id):
    """Edit an existing event."""
    event = db.session.get(Event, event_id)
    if not event:
        flash("Event not found.", "danger")
        return redirect(url_for("admin.events"))

    form = EventForm(obj=event)
    if form.validate_on_submit():
        event.title = form.title.data
        event.description = form.description.data
        event.category_id = form.category_id.data
        event.venue_id = form.venue_id.data
        event.date = form.date.data
        event.price = form.price.data
        event.total_tickets = form.total_tickets.data
        # Update available tickets proportionally
        diff = form.total_tickets.data - event.total_tickets
        event.available_tickets = max(0, event.available_tickets + diff)
        event.total_tickets = form.total_tickets.data
        event.image_url = form.image_url.data or None
        db.session.commit()
        flash("Event updated successfully!", "success")
        return redirect(url_for("admin.events"))

    return render_template("admin/event_edit.html", form=form, event=event)


@admin_bp.route("/events/<int:event_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_event(event_id):
    """Delete or deactivate an event."""
    event = db.session.get(Event, event_id)
    if not event:
        flash("Event not found.", "danger")
        return redirect(url_for("admin.events"))

    action = request.form.get("action", "deactivate")
    if action == "delete":
        db.session.delete(event)
        flash("Event deleted permanently.", "info")
    else:
        event.is_active = False
        flash("Event deactivated.", "info")

    db.session.commit()
    return redirect(url_for("admin.events"))


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    """List all users for management."""
    page = request.args.get("page", 1, type=int)
    pagination = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template("admin/users.html", pagination=pagination)


@admin_bp.route("/users/<int:user_id>/block", methods=["POST"])
@login_required
@admin_required
def block_user(user_id):
    """Block a user."""
    user = db.session.get(User, user_id)
    if user and user.id != current_user.id:
        user.is_blocked = True
        db.session.commit()
        flash(f"User '{user.username}' has been blocked.", "warning")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/unblock", methods=["POST"])
@login_required
@admin_required
def unblock_user(user_id):
    """Unblock a user."""
    user = db.session.get(User, user_id)
    if user:
        user.is_blocked = False
        db.session.commit()
        flash(f"User '{user.username}' has been unblocked.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/reviews")
@login_required
@admin_required
def reviews():
    """Moderate reviews."""
    page = request.args.get("page", 1, type=int)
    pagination = Review.query.order_by(Review.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template("admin/reviews.html", pagination=pagination)


@admin_bp.route("/reviews/<int:review_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_review(review_id):
    """Delete a review (admin moderation)."""
    review = db.session.get(Review, review_id)
    if review:
        review.is_deleted = True
        db.session.commit()
        flash("Review removed.", "info")
    return redirect(url_for("admin.reviews"))
