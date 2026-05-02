"""Flask-WTF forms for Fishka application."""

from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    BooleanField,
    TextAreaField,
    IntegerField,
    FloatField,
    SelectField,
    DateTimeField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    EqualTo,
    NumberRange,
    ValidationError,
    URL,
)
from .models import User, Category, Venue


class RegistrationForm(FlaskForm):
    """User registration form with validation."""

    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=3, max=64)],
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Email(), Length(max=120)],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6, max=128)],
    )
    password2 = PasswordField(
        "Repeat Password",
        validators=[DataRequired(), EqualTo("password")],
    )
    submit = SubmitField("Register")

    def validate_username(self, username):
        """Check if username is already taken."""
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError("This username is already taken.")

    def validate_email(self, email):
        """Check if email is already registered."""
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError("This email is already registered.")


class LoginForm(FlaskForm):
    """User login form."""

    email = StringField(
        "Email",
        validators=[DataRequired(), Email()],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired()],
    )
    remember_me = BooleanField("Remember Me")
    submit = SubmitField("Sign In")


class EventForm(FlaskForm):
    """Form for creating/editing events (admin)."""

    title = StringField(
        "Title",
        validators=[DataRequired(), Length(min=3, max=256)],
    )
    description = TextAreaField(
        "Description",
        validators=[DataRequired(), Length(min=10)],
    )
    category_id = SelectField("Category", coerce=int, validators=[DataRequired()])
    venue_id = SelectField("Venue", coerce=int, validators=[DataRequired()])
    date = DateTimeField("Date", validators=[DataRequired()])
    price = FloatField("Price", validators=[DataRequired(), NumberRange(min=0)])
    total_tickets = IntegerField(
        "Total Tickets",
        validators=[DataRequired(), NumberRange(min=1)],
    )
    image_url = StringField("Image URL", validators=[URL(message="Must be a valid URL")])
    submit = SubmitField("Save Event")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.category_id.choices = [
            (c.id, c.name) for c in Category.query.order_by(Category.name).all()
        ]
        self.venue_id.choices = [
            (v.id, v.name) for v in Venue.query.order_by(Venue.name).all()
        ]


class ReviewForm(FlaskForm):
    """Form for submitting event reviews."""

    rating = SelectField(
        "Rating",
        choices=[(str(i), str(i)) for i in range(1, 6)],
        coerce=int,
        validators=[DataRequired(), NumberRange(min=1, max=5)],
    )
    comment = TextAreaField(
        "Review",
        validators=[DataRequired(), Length(min=5, max=2000)],
    )
    submit = SubmitField("Submit Review")


class ProfileForm(FlaskForm):
    """Form for updating user profile."""

    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=3, max=64)],
    )
    email = StringField(
        "Email",
        validators=[DataRequired(), Email(), Length(max=120)],
    )
    avatar_url = StringField("Avatar URL", validators=[URL(message="Must be a valid URL")])
    submit = SubmitField("Update Profile")

    def __init__(self, original_username, original_email, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email

    def validate_username(self, username):
        if username.data != self.original_username:
            user = User.query.filter_by(username=username.data).first()
            if user is not None:
                raise ValidationError("This username is already taken.")

    def validate_email(self, email):
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data).first()
            if user is not None:
                raise ValidationError("This email is already registered.")


class ChangePasswordForm(FlaskForm):
    """Form for changing user password."""

    old_password = PasswordField(
        "Current Password",
        validators=[DataRequired()],
    )
    new_password = PasswordField(
        "New Password",
        validators=[DataRequired(), Length(min=6, max=128)],
    )
    new_password2 = PasswordField(
        "Repeat New Password",
        validators=[DataRequired(), EqualTo("new_password")],
    )
    submit = SubmitField("Change Password")
