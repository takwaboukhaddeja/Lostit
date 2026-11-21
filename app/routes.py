from flask import Blueprint, render_template, request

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

