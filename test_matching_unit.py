from types import SimpleNamespace
from app.matching import (
    compare_category,
    compare_color,
    compare_keywords,
    compare_location,
    compare_date,
    classify_match,
    compare_images
)



def test_matching_categories():
    lost_item = SimpleNamespace(category="Electronics")
    found_item = SimpleNamespace(category="Electronics")

    assert compare_category(lost_item, found_item) == 30


def test_different_categories():
    lost_item = SimpleNamespace(category="Electronics")
    found_item = SimpleNamespace(category="Clothing")

    assert compare_category(lost_item, found_item) == 0


def test_missing_category():
    lost_item = SimpleNamespace(category=None)
    found_item = SimpleNamespace(category="Electronics")

    assert compare_category(lost_item, found_item) == 0

def test_matching_colors():
    lost_item = SimpleNamespace(color="Black")
    found_item = SimpleNamespace(color="black")

    assert compare_color(lost_item, found_item) == 20


def test_different_colors():
    lost_item = SimpleNamespace(color="Black")
    found_item = SimpleNamespace(color="White")

    assert compare_color(lost_item, found_item) == 0


def test_matching_keywords():
    lost_item = SimpleNamespace(
        title="Black smartphone",
        description="Lost my smartphone"
    )
    found_item = SimpleNamespace(
        title="Smartphone found",
        description="Found a smartphone"
    )

    assert compare_keywords(lost_item, found_item) > 0


def test_matching_locations():
    lost_item = SimpleNamespace(location="University")
    found_item = SimpleNamespace(location=" university ")

    assert compare_location(lost_item, found_item) == 15


def test_different_locations():
    lost_item = SimpleNamespace(location="University")
    found_item = SimpleNamespace(location="Library")

    assert compare_location(lost_item, found_item) == 0


def test_matching_dates():
    from datetime import date

    lost_item = SimpleNamespace(event_date=date(2026, 12, 1))
    found_item = SimpleNamespace(event_date=date(2026, 12, 1))

    assert compare_date(lost_item, found_item) == 10

def test_high_match_classification():
    assert classify_match(85) == "High Match"


def test_possible_match_classification():
    assert classify_match(55) == "Possible Match"


def test_low_match_classification():
    assert classify_match(25) == "Low Match"


def test_classification_boundaries():
    assert classify_match(40) == "Possible Match"
    assert classify_match(70) == "High Match"

def test_missing_color():
    lost_item = SimpleNamespace(color=None)
    found_item = SimpleNamespace(color="Black")

    assert compare_color(lost_item, found_item) == 0


def test_missing_keywords():
    lost_item = SimpleNamespace(title=None, description=None)
    found_item = SimpleNamespace(
        title="Black smartphone",
        description="Found item"
    )

    assert compare_keywords(lost_item, found_item) == 0


def test_missing_location():
    lost_item = SimpleNamespace(location=None)
    found_item = SimpleNamespace(location="University")

    assert compare_location(lost_item, found_item) == 0


def test_missing_dates():
    lost_item = SimpleNamespace(event_date=None)
    found_item = SimpleNamespace(event_date=None)

    assert compare_date(lost_item, found_item) == 0

def test_missing_image_files():
    result = compare_images(
        "missing_image_1.jpg",
        "missing_image_2.jpg"
    )

    assert result is None


def test_same_image_comparison():
    result = compare_images(
        "test_images/image1.png",
        "test_images/image1.png"
    )

    assert result == 100.0


def test_different_image_comparison():
    result = compare_images(
        "test_images/image1.png",
        "test_images/image3.png"
    )

    assert result == 0