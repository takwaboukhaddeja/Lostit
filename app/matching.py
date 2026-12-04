import re
import os
from flask import current_app
from app.models import Item
from app.image_matching import compare_images



def compare_category(lost_item, found_item):
    """Compare the categories of two items."""

    lost_category = (lost_item.category or "").strip().casefold()
    found_category = (found_item.category or "").strip().casefold()

    if not lost_category or not found_category:
        return 0

    if lost_category == found_category:
        return 30

    return 0


def compare_color(lost_item, found_item):
    """Compare the colors of two items."""

    lost_color = (lost_item.color or "").strip().casefold()
    found_color = (found_item.color or "").strip().casefold()

    if not lost_color or not found_color:
        return 0

    if lost_color == found_color:
        return 20

    return 0


def compare_keywords(lost_item, found_item):
    """Compare important words in item titles and descriptions."""

    lost_text = (
        f"{lost_item.title or ''} "
        f"{lost_item.description or ''}"
    ).casefold()

    found_text = (
        f"{found_item.title or ''} "
        f"{found_item.description or ''}"
    ).casefold()

    lost_words = set(re.findall(r"\b\w+\b", lost_text))
    found_words = set(re.findall(r"\b\w+\b", found_text))

    if not lost_words:
        return 0

    common_words = lost_words.intersection(found_words)

    similarity = len(common_words) / len(lost_words)

    return round(similarity * 25)


def compare_location(lost_item, found_item):
    """Compare the reported locations of two items."""

    lost_location = (lost_item.location or "").strip().casefold()
    found_location = (found_item.location or "").strip().casefold()

    if not lost_location or not found_location:
        return 0

    if lost_location == found_location:
        return 15

    return 0

def compare_date(lost_item, found_item):
    """
    Compare the dates of lost and found reports.
    """

    if not lost_item.event_date or not found_item.event_date:
        return 0

    difference = abs(
        (lost_item.event_date - found_item.event_date).days
    )

    if difference == 0:
        return 10
    elif difference <= 3:
        return 8
    elif difference <= 7:
        return 5
    elif difference <= 14:
        return 2

    return 0


def calculate_text_match_details(lost_item, found_item):
    """
    Calculate each text matching component
    and return the individual scores.
    """

    category_score = compare_category(lost_item, found_item)
    color_score = compare_color(lost_item, found_item)
    keyword_score = compare_keywords(lost_item, found_item)
    location_score = compare_location(lost_item, found_item)
    date_score = compare_date(lost_item, found_item)

    total_score = (
        category_score
        + color_score
        + keyword_score
        + location_score
        + date_score
    )

    return {
        "category": category_score,
        "color": color_score,
        "keywords": keyword_score,
        "location": location_score,
        "date": date_score,
        "total": total_score
    }


def calculate_text_match_score(lost_item, found_item):
    """
    Calculate the total text matching score.
    """

    details = calculate_text_match_details(
        lost_item,
        found_item
    )

    return details["total"]



def calculate_match_score(lost_item, found_item):
    """
    Combine detailed text matching and image matching.
    Text contributes 80%, images contribute 20%.
    """

    details = calculate_text_match_details(
        lost_item,
        found_item
    )

    text_score = details["total"]

    lost_image = get_image_path(lost_item)
    found_image = get_image_path(found_item)

    image_score = None

    if (
        lost_image
        and found_image
        and os.path.exists(lost_image)
        and os.path.exists(found_image)
    ):
        image_score = compare_images(
    lost_image,
    found_image
)

    if image_score is not None:
      combined_score = (
         text_score * 0.8 +
         image_score * 0.2
    )
    else:
        combined_score = text_score

    details["image"] = image_score
    details["combined"] = round(combined_score)

    return details


def classify_match(score):
    """
    Classify a potential match based on its score.
    """

    if score >= 70:
        return "High Match"
    elif score >= 40:
        return "Possible Match"

    return "Low Match"


def find_matches(lost_item):
    """
    Find and rank potential found-item matches
    for a lost item.
    """

    found_items = Item.query.filter_by(
        report_type="Found",
        status="Open"
    ).all()

    matches = []

    for found_item in found_items:

        details = calculate_match_score(
            lost_item,
            found_item
        )

        score = details["combined"]

        if score >= 40:
            matches.append({
                "item": found_item,
                "score": score,
                "image_score": details["image"],
                "classification": classify_match(score),
                "details": details
            })

    matches.sort(
        key=lambda match: match["score"],
        reverse=True
    )

    return matches


def get_image_path(item):
    """
    Get the full path of an item's uploaded image.
    """

    if not item.image_filename:
        return None

    upload_folder = os.path.abspath(
        os.path.join(current_app.root_path, "..", "uploads")
    )

    return os.path.join(
        upload_folder,
        item.image_filename
    )
