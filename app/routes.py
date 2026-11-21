from datetime import date
from flask import Blueprint, render_template, request, session, redirect, url_for
from app import db
from app.models import User, Item
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
main = Blueprint("main", __name__)


def login_required(route_function):
    @wraps(route_function)
    def decorated_function(*args, **kwargs):

        # Check whether a user is logged in
        if "user_id" not in session:
            return redirect(url_for("main.login"))

        return route_function(*args, **kwargs)

    return decorated_function
def get_sample_items():
    return [
        {
            "id": 1,
            "title": "Black Wallet",
            "category": "Accessories",
            "location": "Tunis",
            "type": "Lost"
        },
        {
            "id": 2,
            "title": "Blue Backpack",
            "category": "Bags",
            "location": "Sousse",
            "type": "Found"
        },
        {
            "id": 3,
            "title": "Silver Keys",
            "category": "Personal Items",
            "location": "Tunis",
            "type": "Lost"
        }
    ]
@main.route("/")
def home():
    return render_template("index.html")

@main.route("/items")
def items():
    all_items = Item.query.order_by(Item.created_at.desc()).all()

    return render_template(
        "items.html",
        items=all_items,
        page_title="Browse Lost & Found Items",
        page_description="Explore items reported by our community."
    )


@main.route("/lost-items")
def lost_items():
    lost = Item.query.filter_by(
        report_type="Lost"
    ).order_by(Item.created_at.desc()).all()

    return render_template(
        "items.html",
        items=lost,
        page_title="Lost Items",
        page_description="Browse items that people in our community have lost."
    )


@main.route("/found-items")
def found_items():
    found = Item.query.filter_by(
        report_type="Found"
    ).order_by(Item.created_at.desc()).all()

    return render_template(
        "items.html",
        items=found,
        page_title="Found Items",
        page_description="Browse items that people in our community have found."
    )

@main.route("/items/<int:item_id>")
def item_detail(item_id):

    item = db.session.get(Item, item_id)

    if item is None:
        return "Item not found", 404

    return render_template("item_detail.html", item=item)


@main.route("/report", methods=["GET", "POST"])
@main.route("/report", methods=["GET", "POST"])
@login_required
def report():

    if request.method == "POST":

        # Get information from the form
        report_type = request.form.get("report_type", "").strip()
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        color = request.form.get("color", "").strip()
        location = request.form.get("location", "").strip()
        event_date = request.form.get("event_date", "")

        # Check required fields
        if not all([
            report_type, title, category,
            description, location, event_date
        ]):
            return render_template(
                "report.html",
                error_message="Please complete all required fields."
            )

        # Check report type
        if report_type not in ["Lost", "Found"]:
            return render_template(
                "report.html",
                error_message="Please select a valid report type."
            )

        # Convert the date into a Python date object
        try:
            event_date = date.fromisoformat(event_date)
        except ValueError:
            return render_template(
                "report.html",
                error_message="Please enter a valid date."
            )

        # Create the report
        new_item = Item(
            user_id=session["user_id"],
            title=title,
            category=category,
            description=description,
            color=color,
            location=location,
            report_type=report_type,
            event_date=event_date
        )

        # Save the report in the database
        db.session.add(new_item)
        db.session.commit()

        return render_template(
            "report.html",
            success_message="Your report was successfully saved!"
        )

    return render_template("report.html")


@main.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        # Get information from the registration form
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Check that all fields are completed
        if not all([username, email, password, confirm_password]):
            return render_template(
                "register.html",
                error_message="Please complete all fields."
            )

        # Check password confirmation
        if password != confirm_password:
            return render_template(
                "register.html",
                error_message="Passwords do not match."
            )

        # Check whether username or email already exists
        existing_user = User.query.filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if existing_user:
            return render_template(
                "register.html",
                error_message="Username or email is already registered."
            )

        # Hash the password
        hashed_password = generate_password_hash(password)

        # Create a new user
        new_user = User(
            username=username,
            email=email,
            password_hash=hashed_password
        )

        # Save the user in the database
        db.session.add(new_user)
        db.session.commit()

        return render_template(
            "register.html",
            success_message="Your account was created successfully!"
        )

    return render_template("register.html")



@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        # Get login information
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Check that both fields are completed
        if not email or not password:
            return render_template(
                "login.html",
                error_message="Please enter your email and password."
            )

        # Find the user by email
        user = User.query.filter_by(email=email).first()

        # Verify the password
        if user is None or not check_password_hash(
            user.password_hash, password
        ):
            return render_template(
                "login.html",
                error_message="Invalid email or password."
            )

        # Start a new user session
        session.clear()
        session["user_id"] = user.id

        # Redirect to the dashboard
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


@main.route("/dashboard")
@login_required
def dashboard():
    user = db.session.get(User, session["user_id"])

    if user is None:
        session.clear()
        return redirect(url_for("main.login"))

    # Retrieve reports belonging to this user
    user_items = Item.query.filter_by(
        user_id=user.id
    ).order_by(Item.created_at.desc()).all()

    return render_template(
        "dashboard.html",
        user=user,
        items=user_items
    )
@main.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("main.home"))
