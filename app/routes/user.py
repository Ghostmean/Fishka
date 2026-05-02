"""User profile routes: dashboard, tickets, reviews, profile settings."""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Ticket, Review, Order, Event
from app.forms import ReviewForm, ProfileForm, ChangePasswordForm

user_bp = Blueprint("user", __name__)


@user_bp.route("/dashboard")
@login_required
def dashboard():
    """User dashboard with overview."""
    orders = (
        Order.query.filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .limit(5)
        .all()
    )
    reviews = (
        Review.query.filter_by(user_id=current_user.id, is_deleted=False)
        .order_by(Review.created_at.desc())
        .limit(5)
        .all()
    )
    ticket_count = Ticket.query.filter_by(user_id=current_user.id).count()

    return render_template(
        "user/dashboard.html",
        orders=orders,
        reviews=reviews,
        ticket_count=ticket_count,
    )


@user_bp.route("/tickets")
@login_required
def tickets():
    """View user's tickets (active and past)."""
    from datetime import datetime

    active_tickets = (
        db.session.query(Ticket)
        .join(Event)
        .filter(
            Ticket.user_id == current_user.id,
            Event.date >= datetime.utcnow(),
        )
        .order_by(Event.date.asc())
        .all()
    )
    past_tickets = (
        db.session.query(Ticket)
        .join(Event)
        .filter(
            Ticket.user_id == current_user.id,
            Event.date < datetime.utcnow(),
        )
        .order_by(Event.date.desc())
        .all()
    )

    return render_template(
        "user/tickets.html",
        active_tickets=active_tickets,
        past_tickets=past_tickets,
    )


@user_bp.route("/reviews")
@login_required
def reviews():
    """View user's own reviews."""
    user_reviews = (
        Review.query.filter_by(user_id=current_user.id)
        .order_by(Review.created_at.desc())
        .all()
    )
    return render_template("user/reviews.html", reviews=user_reviews)


@user_bp.route("/reviews/add/<int:event_id>", methods=["GET", "POST"])
@login_required
def add_review(event_id):
    """Add a review for a purchased event."""
    event = db.session.get(Event, event_id)
    if not event:
        flash("Event not found.", "danger")
        return redirect(url_for("main.catalog"))

    # Check if user has purchased this event
    has_purchased = (
        db.session.query(Ticket)
        .filter_by(user_id=current_user.id, event_id=event_id)
        .first()
    )
    if not has_purchased:
        flash("You can only review events you have purchased tickets for.", "warning")
        return redirect(url_for("main.event_detail", event_id=event_id))

    # Check if user already reviewed this event
    existing_review = Review.query.filter_by(
        user_id=current_user.id, event_id=event_id, is_deleted=False
    ).first()
    if existing_review:
        flash("You have already reviewed this event.", "warning")
        return redirect(url_for("main.event_detail", event_id=event_id))

    form = ReviewForm()
    if form.validate_on_submit():
        review = Review(
            user_id=current_user.id,
            event_id=event_id,
            rating=form.rating.data,
            comment=form.comment.data,
        )
        db.session.add(review)
        db.session.commit()
        flash("Review submitted successfully!", "success")
        return redirect(url_for("main.event_detail", event_id=event_id))

    return render_template("user/review_form.html", form=form, event=event)


@user_bp.route("/reviews/<int:review_id>/edit", methods=["GET", "POST"])
@login_required
def edit_review(review_id):
    """Edit user's own review."""
    review = db.session.get(Review, review_id)
    if not review or review.user_id != current_user.id:
        flash("You cannot edit this review.", "danger")
        return redirect(url_for("user.reviews"))

    if request.method == "POST":
        rating = request.form.get("rating", type=int)
        comment = request.form.get("comment", "").strip()
        if rating and 1 <= rating <= 5 and len(comment) >= 5:
            review.rating = rating
            review.comment = comment
            db.session.commit()
            flash("Review updated.", "success")
            return redirect(url_for("user.reviews"))
        flash("Please provide a valid rating (1-5) and comment (min 5 chars).", "danger")

    return render_template("user/review_form.html", form=None, review=review)


@user_bp.route("/reviews/<int:review_id>/delete", methods=["POST"])
@login_required
def delete_review(review_id):
    """Delete user's own review."""
    review = db.session.get(Review, review_id)
    if not review or review.user_id != current_user.id:
        flash("You cannot delete this review.", "danger")
        return redirect(url_for("user.reviews"))

    review.is_deleted = True
    db.session.commit()
    flash("Review deleted.", "info")
    return redirect(url_for("user.reviews"))


@user_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """View and update user profile."""
    profile_form = ProfileForm(
        original_username=current_user.username,
        original_email=current_user.email,
    )
    password_form = ChangePasswordForm(prefix="password")

    if profile_form.validate_on_submit():
        current_user.username = profile_form.username.data
        current_user.email = profile_form.email.data
        if profile_form.avatar_url.data:
            current_user.avatar_url = profile_form.avatar_url.data
        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("user.profile"))

    if request.method == "GET":
        profile_form.username.data = current_user.username
        profile_form.email.data = current_user.email
        profile_form.avatar_url.data = current_user.avatar_url or ""

    return render_template(
        "user/profile.html",
        profile_form=profile_form,
        password_form=password_form,
    )


@user_bp.route("/profile/change-password", methods=["POST"])
@login_required
def change_password():
    """Change user password."""
    form = ChangePasswordForm(prefix="password")
    if form.validate_on_submit():
        if not current_user.check_password(form.old_password.data):
            flash("Current password is incorrect.", "danger")
        else:
            current_user.set_password(form.new_password.data)
            db.session.commit()
            flash("Password changed successfully!", "success")
        return redirect(url_for("user.profile"))

    for field, errors in form.errors.items():
        for error in errors:
            flash(error, "danger")

    return redirect(url_for("user.profile"))
