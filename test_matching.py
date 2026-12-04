from types import SimpleNamespace
from app import create_app
from app.models import Item

from app.matching import (
    find_matches,
    compare_category,
    compare_color,
    compare_keywords,
    compare_location,
    compare_date
)

app = create_app()

with app.app_context():

    lost_item = Item.query.filter_by(
        report_type="Lost"
    ).first()

    if lost_item is None:
        print("No Lost items found in the database.")

    else:
        matches = find_matches(lost_item)

        if not matches:
            print("No potential matches found.")

        for match in matches:

            print("\nFound Item:", match["item"].title)
            print("Overall Score:", match["score"])
            print("Classification:", match["classification"])

            print("\nMatching Breakdown:")

            for key, value in match["details"].items():
                print(f"{key.capitalize()}: {value}")

            print("--------------------------")

# Test missing information

print("\nTESTING MISSING INFORMATION")

incomplete_lost = SimpleNamespace(
    category=None,
    color=None,
    title=None,
    description=None,
    location=None,
    event_date=None
)

incomplete_found = SimpleNamespace(
    category=None,
    color=None,
    title=None,
    description=None,
    location=None,
    event_date=None
)

print("Category:", compare_category(incomplete_lost, incomplete_found))
print("Color:", compare_color(incomplete_lost, incomplete_found))
print("Keywords:", compare_keywords(incomplete_lost, incomplete_found))
print("Location:", compare_location(incomplete_lost, incomplete_found))
print("Date:", compare_date(incomplete_lost, incomplete_found))

print("\nTESTING PARTIAL INFORMATION")

partial_lost = SimpleNamespace(
    category="Electronics",
    color=None,
    title="Black smartphone",
    description="Lost my smartphone",
    location=None,
    event_date=None
)

partial_found = SimpleNamespace(
    category="electronics",
    color="Black",
    title="Smartphone found",
    description="Found a smartphone",
    location="University",
    event_date=None
)

print("Category:", compare_category(partial_lost, partial_found))
print("Color:", compare_color(partial_lost, partial_found))
print("Keywords:", compare_keywords(partial_lost, partial_found))
print("Location:", compare_location(partial_lost, partial_found))
print("Date:", compare_date(partial_lost, partial_found))

from app.matching import classify_match

print("\nTESTING MATCH CLASSIFICATION")

print("Score 85:", classify_match(85))
print("Score 55:", classify_match(55))
print("Score 25:", classify_match(25))
print("Score 40:", classify_match(40))
print("Score 70:", classify_match(70))

print("\nTESTING COMBINED SCORE")

text_score = 90
image_score = 70

combined_score = round(
    text_score * 0.8 +
    image_score * 0.2
)

print("Text Score:", text_score)
print("Image Score:", image_score)
print("Combined Score:", combined_score)

from app.image_matching import compare_images

print("\nTESTING MISSING IMAGE FILES")

result = compare_images(
    "missing_image_1.jpg",
    "missing_image_2.jpg"
)

print("Image comparison result:", result)

if result is None:
    print("PASS: Missing images handled correctly.")
else:
    print("FAIL: Unexpected result.")

print("\nTESTING VALID IMAGE COMPARISON")

result = compare_images(
    "test_images/image1.png",
    "test_images/image1.png"
)

print("Image comparison result:", result)

if result is not None and result > 0:
    print("PASS: Valid images compared successfully.")
else:
    print("FAIL: Image comparison did not work.")

print("\nTESTING DIFFERENT IMAGES")

result = compare_images(
    "test_images/image1.png",
    "test_images/image3.png"
)

print("Image comparison result:", result)

if result is not None:
    print("PASS: Different images were processed successfully.")
else:
    print("FAIL: Image comparison was unavailable.")