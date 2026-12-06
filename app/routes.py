from datetime import date
from flask import Blueprint, render_template, request, session, redirect, url_for, current_app, send_from_directory, flash
from app import db
from app.models import User, Item, Claim
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
import uuid
from app.matching import find_matches
from werkzeug.utils import secure_filename
from sqlalchemy import or_
from PIL import Image, UnidentifiedImageError
from email.message import EmailMessage
import smtplib
import ssl
main = Blueprint("main", __name__)
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )

def is_valid_image(image_file, filename):
    if not allowed_file(filename):
        return False

    extension = filename.rsplit(".", 1)[1].lower()

    expected_formats = {
        "jpg": "JPEG",
        "jpeg": "JPEG",
        "png": "PNG",
        "webp": "WEBP"
    }

    try:
        image_file.stream.seek(0)

        with Image.open(image_file.stream) as img:
            if img.format != expected_formats[extension]:
                return False

            img.verify()

        image_file.stream.seek(0)
        return True

    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        image_file.stream.seek(0)
        return False


def login_required(route_function):
    @wraps(route_function)
    def decorated_function(*args, **kwargs):

        # Check whether a user is logged in
        if "user_id" not in session:
            return redirect(url_for("main.login"))

        return route_function(*args, **kwargs)

    return decorated_function
def send_claim_contact_email(claim, claimant, message_text):
    """Send a private claimant-to-finder message using configured SMTP."""
    host = current_app.config.get("SMTP_HOST")
    port = current_app.config.get("SMTP_PORT", 587)
    username = current_app.config.get("SMTP_USERNAME")
    password = current_app.config.get("SMTP_PASSWORD")
    from_email = current_app.config.get("SMTP_FROM_EMAIL")

    if not host or not from_email:
        raise RuntimeError("Email sending is not configured.")

    finder = claim.item.owner
    email_message = EmailMessage()
    email_message["From"] = from_email
    email_message["To"] = finder.email
    email_message["Reply-To"] = claimant.email
    email_message["Subject"] = f"Lostit claim update: {claim.item.title}"
    email_message.set_content(
        f"Hello {finder.username},\n\n"
        f"{claimant.username} has sent you a message about the {claim.status.lower()} "
        f"ownership claim for your found-item report: {claim.item.title}.\n\n"
        f"Message from {claimant.username}:\n{message_text}\n\n"
        "You can reply directly to this email to contact the claimant.\n\n"
        "This message was sent through Lostit."
    )

    if current_app.config.get("SMTP_USE_SSL"):
        with smtplib.SMTP_SSL(
            host, port, timeout=20, context=ssl.create_default_context()
        ) as server:
            if username and password:
                server.login(username, password)
            server.send_message(email_message)
    else:
        with smtplib.SMTP(host, port, timeout=20) as server:
            server.ehlo()
            if current_app.config.get("SMTP_USE_TLS", True):
                server.starttls(context=ssl.create_default_context())
                server.ehlo()
            if username and password:
                server.login(username, password)
            server.send_message(email_message)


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
@main.route("/uploads/<filename>")
def uploaded_file(filename):
    upload_folder = os.path.abspath(
        os.path.join(
            current_app.root_path,
            "..",
            current_app.config["UPLOAD_FOLDER"]
        )
    )

    return send_from_directory(upload_folder, filename)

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
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    location = request.args.get("location", "").strip()

    query = Item.query.filter_by(report_type="Lost")

    # Search in the item title or description
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Item.title.ilike(search_term),
                Item.description.ilike(search_term)
            )
        )

    # Filter by category
    if category:
        query = query.filter(Item.category == category)

    # Filter by location
    if location:
        query = query.filter(Item.location.ilike(f"%{location}%"))

    lost = query.order_by(Item.created_at.desc()).all()

    return render_template(
        "items.html",
        items=lost,
        page_title="Lost Items",
        page_description="Browse items that people in our community have lost.",
        search=search,
        selected_category=category,
        selected_location=location
    )


@main.route("/found-items")
def found_items():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    location = request.args.get("location", "").strip()

    query = Item.query.filter_by(report_type="Found")

    # Search in the item title or description
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Item.title.ilike(search_term),
                Item.description.ilike(search_term)
            )
        )

    # Filter by category
    if category:
        query = query.filter(Item.category == category)

    # Filter by location
    if location:
        query = query.filter(Item.location.ilike(f"%{location}%"))

    found = query.order_by(Item.created_at.desc()).all()

    return render_template(
        "items.html",
        items=found,
        page_title="Found Items",
        page_description="Browse items that people in our community have found.",
        search=search,
        selected_category=category,
        selected_location=location
    )

@main.route("/items/<int:item_id>")
def item_detail(item_id):

    item = db.session.get(Item, item_id)

    if item is None:
        return "Item not found", 404

    matches = []

    # Find potential matches for Lost Items
    if item.report_type == "Lost":
        matches = find_matches(item)

    return render_template(
        "item_detail.html",
        item=item,
        matches=matches
    )



@main.route("/items/<int:item_id>/claim", methods=["POST"])
@login_required
def submit_claim(item_id):

    item = db.session.get(Item, item_id)

    if item is None:
        return "Item not found", 404

    # Only Found Items can receive ownership claims
    if item.report_type != "Found":
        return "You can only claim a found item.", 400
    # Prevent claims on items that are already claimed or resolved
    if item.status != "Open":
       flash("This item is no longer accepting ownership claims.", "error")
       return redirect(url_for("main.item_detail", item_id=item.id))

    claimant_id = session["user_id"]

    # Prevent users from claiming their own reports
    if item.user_id == claimant_id:
        return "You cannot claim your own report.", 403

    # Prevent duplicate claims
    existing_claim = Claim.query.filter_by(
        item_id=item.id,
        claimant_id=claimant_id
    ).first()

  
    if existing_claim:
        flash(
            "You have already submitted a claim for this item.",
            "error"
        )
        return redirect(url_for("main.item_detail", item_id=item.id))


    # Get the ownership explanation
    message = request.form.get("message", "").strip()

    if not message:
        return "Please explain why this item belongs to you.", 400

    # Create the new claim
    new_claim = Claim(
        item_id=item.id,
        claimant_id=claimant_id,
        message=message,
        status="Pending"
    )

    db.session.add(new_claim)
    db.session.commit()
    flash("Your ownership claim was submitted successfully! It is now pending review.", "success")
    return redirect(url_for("main.item_detail", item_id=item.id))
@main.route("/claims/<int:claim_id>/<action>", methods=["POST"])
@login_required
def review_claim(claim_id, action):

    claim = db.session.get(Claim, claim_id)

    if claim is None:
        return "Claim not found", 404

    # Only the owner of the found item can review its claims
    if claim.item.user_id != session["user_id"]:
        return "You are not allowed to review this claim.", 403

    # Only pending claims can be reviewed
    if claim.status != "Pending":
        flash("This claim has already been reviewed.", "error")
        return redirect(url_for("main.dashboard"))

    # Accept or reject the claim
    if action == "accept":
        claim.status = "Accepted"
        claim.item.status = "Claimed"

        # Reject all other pending claims for this item
        other_claims = Claim.query.filter(
          Claim.item_id == claim.item_id,
          Claim.id != claim.id,
          Claim.status == "Pending"
        ).all()

        for other_claim in other_claims:
          other_claim.status = "Rejected"

        flash("Ownership claim accepted successfully!", "success")

    elif action == "reject":
        claim.status = "Rejected"

        flash("Ownership claim rejected.", "success")

    else:
        return "Invalid action.", 400

    db.session.commit()

    return redirect(url_for("main.dashboard"))
@main.route("/claims/<int:claim_id>/contact", methods=["POST"])
@login_required
def contact_finder(claim_id):
    claim = db.session.get(Claim, claim_id)

    if claim is None:
        return "Claim not found", 404

    # Only the claimant who owns this claim may contact the finder.
    if claim.claimant_id != session["user_id"]:
        return "You are not allowed to contact the finder for this claim.", 403

    # Contact is available only after the finder has reviewed the claim.
    if claim.status not in {"Accepted", "Rejected"}:
        flash("You can contact the finder after your claim has been reviewed.", "error")
        return redirect(url_for("main.dashboard"))

    message_text = request.form.get("message", "").strip()
    if not message_text:
        flash("Please write a message before sending.", "error")
        return redirect(url_for("main.dashboard"))

    if len(message_text) > 5000:
        flash("Your message is too long. Please keep it under 5,000 characters.", "error")
        return redirect(url_for("main.dashboard"))

    claimant = db.session.get(User, session["user_id"])
    if claimant is None or claim.item.owner is None:
        return "Account information could not be found.", 404

    try:
        send_claim_contact_email(claim, claimant, message_text)
    except (smtplib.SMTPException, OSError, RuntimeError, ValueError):
        current_app.logger.exception("Lostit claim contact email could not be sent.")
        flash("Your message could not be sent. Please check the email settings and try again.", "error")
        return redirect(url_for("main.dashboard"))

    flash("Your message was sent privately to the finder.", "success")
    return redirect(url_for("main.dashboard"))


@main.route("/items/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def edit_item(item_id):

    item = db.session.get(Item, item_id)

    if item is None:
        return "Item not found", 404

    # Make sure this report belongs to the logged-in user
    if item.user_id != session["user_id"]:
        return "You are not allowed to edit this report.", 403

    if request.method == "POST":

        report_type = request.form.get("report_type", "").strip()
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        color = request.form.get("color", "").strip()
        location = request.form.get("location", "").strip()
        event_date = request.form.get("event_date", "")

        if not all([
            report_type, title, category,
            description, location, event_date
        ]):
            return render_template(
                "edit_item.html",
                item=item,
                error_message="Please complete all required fields."
            )

        if report_type not in ["Lost", "Found"]:
            return render_template(
                "edit_item.html",
                item=item,
                error_message="Please select a valid report type."
            )

        try:
            event_date = date.fromisoformat(event_date)
        except ValueError:
            return render_template(
                "edit_item.html",
                item=item,
                error_message="Please enter a valid date."
            )

        # Handle an optional replacement image
        image = request.files.get("image")

        if image and image.filename:
            if not is_valid_image(image, image.filename):
                return render_template(
                    "edit_item.html",
                    item=item,
                    error_message="Invalid image format. Please use a valid JPG, PNG, or WEBP image."
                )

            image_filename = secure_filename(image.filename)

            # Give the uploaded image a unique filename
            extension = image_filename.rsplit(".", 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}.{extension}"

            upload_folder = os.path.abspath(
                os.path.join(
                    current_app.root_path,
                    "..",
                    current_app.config["UPLOAD_FOLDER"]
                )
            )

            os.makedirs(upload_folder, exist_ok=True)

            image.save(os.path.join(upload_folder, unique_filename))

            # Remove the previous image after the new one is saved
            if item.image_filename:
                old_image_path = os.path.join(
                    upload_folder,
                    item.image_filename
                )

                if os.path.isfile(old_image_path):
                    os.remove(old_image_path)

            item.image_filename = unique_filename

        # Update the existing database record
        item.report_type = report_type
        item.title = title
        item.category = category
        item.description = description
        item.color = color
        item.location = location
        item.event_date = event_date

        db.session.commit()

        return redirect(url_for("main.dashboard"))

    return render_template("edit_item.html", item=item)

@main.route("/items/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id):

    item = db.session.get(Item, item_id)

    if item is None:
        return "Item not found", 404

    # Make sure this report belongs to the logged-in user
    if item.user_id != session["user_id"]:
        return "You are not allowed to delete this report.", 403

    # Delete the associated image file, if one exists.
    if item.image_filename:
        upload_folder = os.path.abspath(
            os.path.join(current_app.root_path, "..", current_app.config["UPLOAD_FOLDER"])
        )
        image_path = os.path.join(upload_folder, os.path.basename(item.image_filename))
        if os.path.isfile(image_path):
            os.remove(image_path)

    db.session.delete(item)
    db.session.commit()
    flash("Your report was deleted.", "success")
    return redirect(url_for("main.dashboard"))


@main.route("/report", methods=["GET", "POST"])
@login_required
def report():

    if request.method == "POST":

        report_type = request.form.get("report_type", "").strip()
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        color = request.form.get("color", "").strip()
        location = request.form.get("location", "").strip()
        event_date = request.form.get("event_date", "")

        if not all([
            report_type, title, category,
            description, location, event_date
        ]):
            return render_template(
                "report.html",
                error_message="Please complete all required fields.",
                selected_type=report_type
            )

        if report_type not in ["Lost", "Found"]:
            return render_template(
                "report.html",
                error_message="Please select a valid report type.",
                selected_type=report_type
            )

        try:
            event_date = date.fromisoformat(event_date)
        except ValueError:
            return render_template(
                "report.html",
                error_message="Please enter a valid date.",
                selected_type=report_type
            )

        # Handle the optional image upload
        image_file = request.files.get("image")
        image_filename = None

        if image_file and image_file.filename:

            if not is_valid_image(image_file, image_file.filename):
              return render_template(
               "report.html",
                error_message="Invalid image format. Please use JPG, JPEG, PNG, or WEBP.",
                selected_type=report_type
            )

            original_filename = secure_filename(image_file.filename)
            file_extension = original_filename.rsplit(".", 1)[1].lower()

            # Generate a unique filename
            image_filename = f"{uuid.uuid4().hex}.{file_extension}"

            # Find the uploads folder
            upload_folder = os.path.abspath(
                os.path.join(
                    current_app.root_path,
                    "..",
                    current_app.config["UPLOAD_FOLDER"]
                )
            )

            os.makedirs(upload_folder, exist_ok=True)

            # Save the image
            image_file.save(
                os.path.join(upload_folder, image_filename)
            )

        # Create the new database record
        new_item = Item(
            user_id=session["user_id"],
            title=title,
            category=category,
            description=description,
            color=color,
            location=location,
            report_type=report_type,
            event_date=event_date,
            image_filename=image_filename
        )

        db.session.add(new_item)
        db.session.commit()
    

        return render_template(
            "report.html",
            success_message="Your report was successfully saved!"
        )

    selected_type = request.args.get("report_type", "")

    if selected_type not in ["Lost", "Found"]:
        selected_type = ""

    return render_template(
        "report.html",
        selected_type=selected_type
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

    # Get the user's reports
    user_items = Item.query.filter_by(
        user_id=user.id
    ).order_by(Item.created_at.desc()).all()

    # Get potential matches for the user's Lost reports
    potential_matches = {}

    for item in user_items:
        if item.report_type == "Lost":
          matches = find_matches(item)

          if matches:
             potential_matches[item.id] = matches

    # Get claims submitted by this user
    submitted_claims = Claim.query.filter_by(
        claimant_id=user.id
    ).order_by(Claim.created_at.desc()).all()

    # Get claims submitted on this user's items
    incoming_claims = (
        Claim.query
        .join(Item)
        .filter(Item.user_id == user.id)
        .order_by(Claim.created_at.desc())
        .all()
    )

    return render_template(
        "dashboard.html",
        user=user,
        items=user_items,
        submitted_claims=submitted_claims,
        incoming_claims=incoming_claims,
        potential_matches=potential_matches
    )
@main.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("main.home"))
