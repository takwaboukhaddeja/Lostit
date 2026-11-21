from flask import Blueprint, render_template, request
from app import db
from app.models import User
from werkzeug.security import generate_password_hash
main = Blueprint("main", __name__)


@main.route("/")
def home():
    return render_template("index.html")

@main.route("/items")
def items():
    sample_items = [
        {
            "title": "Black Wallet",
            "category": "Accessories",
            "location": "Tunis",
            "type": "Lost"
        },
        {
            "title": "Blue Backpack",
            "category": "Bags",
            "location": "Sousse",
            "type": "Found"
        },
        {
            "title": "Silver Keys",
            "category": "Personal Items",
            "location": "Tunis",
            "type": "Lost"
        }
    ]

    return render_template("items.html", items=sample_items)

@main.route("/items/<int:item_id>")
def item_detail(item_id):

    sample_items = [
        {
            "id": 1,
            "title": "Black Wallet",
            "category": "Accessories",
            "description": "A black leather wallet lost near the city center.",
            "color": "Black",
            "location": "Tunis",
            "type": "Lost"
        },
        {
            "id": 2,
            "title": "Blue Backpack",
            "category": "Bags",
            "description": "A blue backpack found near the university.",
            "color": "Blue",
            "location": "Sousse",
            "type": "Found"
        },
        {
            "id": 3,
            "title": "Silver Keys",
            "category": "Personal Items",
            "description": "A set of silver keys with a small keychain.",
            "color": "Silver",
            "location": "Tunis",
            "type": "Lost"
        }
    ]

    item = next(
        (item for item in sample_items if item["id"] == item_id),
        None
    )

    if item is None:
        return "Item not found", 404

    return render_template("item_detail.html", item=item)



@main.route("/report", methods=["GET", "POST"])
def report():

    success_message = None

    if request.method == "POST":

        report_type = request.form.get("report_type")
        title = request.form.get("title")
        category = request.form.get("category")
        description = request.form.get("description")
        color = request.form.get("color")
        location = request.form.get("location")
        event_date = request.form.get("event_date")

        if not all([report_type, title, category, description, location, event_date]):
            return render_template(
                "report.html",
                error_message="Please complete all required fields."
            )

        success_message = f"Your {report_type.lower()} report for '{title}' was received!"

    return render_template(
        "report.html",
        success_message=success_message
    )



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


@main.route("/login")
def login():
    return render_template("login.html")

@main.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")
