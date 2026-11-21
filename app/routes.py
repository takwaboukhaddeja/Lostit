from flask import Blueprint, render_template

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
