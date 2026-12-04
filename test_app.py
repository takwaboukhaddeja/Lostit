import pytest
from app.models import User, Item, Claim
from app import create_app, db
from io import BytesIO
from PIL import Image
def test_home_page_loads(client):
    response = client.get("/")

    assert response.status_code == 200

@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
    })

    with app.app_context():
        db.drop_all()
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()

def test_lost_items_page_loads(client):
    response = client.get("/lost-items")

    assert response.status_code == 200


def test_found_items_page_loads(client):
    response = client.get("/found-items")

    assert response.status_code == 200

def test_register_page_loads(client):
    response = client.get("/register")

    assert response.status_code == 200
def test_user_registration(client, app):
    response = client.post(
        "/register",
        data={
            "username": "testuser",
            "email": "test@example.com",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!"
        }
    )

    assert response.status_code == 200

    with app.app_context():
        user = User.query.filter_by(
            username="testuser"
        ).first()

        assert user is not None
        assert user.email == "test@example.com"
        assert user.password_hash != "TestPassword123!"
def test_user_login(client, app):
    # First, register a user
    client.post(
        "/register",
        data={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!"
        }
    )

    # Then, log in using the email
    response = client.post(
        "/login",
        data={
            "email": "login@example.com",
            "password": "TestPassword123!"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    # Verify that the session contains the user ID
    with client.session_transaction() as session:
        assert "user_id" in session

def test_dashboard_requires_login(client):
    response = client.get(
        "/dashboard",
        follow_redirects=False
    )

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

def test_user_logout(client):
    # Register a user
    client.post(
        "/register",
        data={
            "username": "logoutuser",
            "email": "logout@example.com",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "logout@example.com",
            "password": "TestPassword123!"
        }
    )

    # Verify login
    with client.session_transaction() as session:
        assert "user_id" in session

    # Log out
    response = client.get(
        "/logout",
        follow_redirects=True
    )

    assert response.status_code == 200

    # Verify session is cleared
    with client.session_transaction() as session:
        assert "user_id" not in session

def test_login_with_wrong_password(client, app):
    # Register a user
    client.post(
        "/register",
        data={
            "username": "wrongpassuser",
            "email": "wrongpass@example.com",
            "password": "CorrectPassword123!",
            "confirm_password": "CorrectPassword123!"
        }
    )

    # Attempt login with an incorrect password
    response = client.post(
        "/login",
        data={
            "email": "wrongpass@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 200

    # Verify that the user was NOT logged in
    with client.session_transaction() as session:
        assert "user_id" not in session

def test_duplicate_email_registration(client):
    # Register the first user
    client.post(
        "/register",
        data={
            "username": "firstuser",
            "email": "duplicate@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Attempt to register another user with the same email
    response = client.post(
        "/register",
        data={
            "username": "seconduser",
            "email": "duplicate@example.com",
            "password": "Password456!",
            "confirm_password": "Password456!"
        }
    )

    assert response.status_code == 200
    assert b"already registered" in response.data.lower()

    # Verify only one account uses that email
    with client.application.app_context():
        users = User.query.filter_by(
            email="duplicate@example.com"
        ).all()

        assert len(users) == 1

def test_duplicate_username_registration(client):
    # Register the first user
    client.post(
        "/register",
        data={
            "username": "sameuser",
            "email": "first@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Attempt to reuse the username
    response = client.post(
        "/register",
        data={
            "username": "sameuser",
            "email": "second@example.com",
            "password": "Password456!",
            "confirm_password": "Password456!"
        }
    )

    assert response.status_code == 200
    assert b"already registered" in response.data.lower()

    # Verify only one account has this username
    with client.application.app_context():
        users = User.query.filter_by(
            username="sameuser"
        ).all()

        assert len(users) == 1

def test_report_page_requires_login(client):
    response = client.get(
        "/report",
        follow_redirects=False
    )

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

def test_logged_in_user_can_access_dashboard(client):
    # Register a user
    client.post(
        "/register",
        data={
            "username": "dashboarduser",
            "email": "dashboard@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "dashboard@example.com",
            "password": "Password123!"
        }
    )

    # Access the dashboard
    response = client.get("/dashboard")

    assert response.status_code == 200

def test_registration_with_mismatched_passwords(client, app):
    response = client.post(
        "/register",
        data={
            "username": "mismatchuser",
            "email": "mismatch@example.com",
            "password": "Password123!",
            "confirm_password": "DifferentPassword123!"
        }
    )

    assert response.status_code == 200
    assert b"Passwords do not match" in response.data

    with app.app_context():
        user = User.query.filter_by(
            username="mismatchuser"
        ).first()

        assert user is None

def test_create_lost_item_report(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "reportuser",
            "email": "report@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "report@example.com",
            "password": "Password123!"
        }
    )

    # Submit a lost-item report
    response = client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Black Backpack",
            "category": "Bags",
            "description": "A black backpack with books inside.",
            "color": "Black",
            "location": "University Library",
            "event_date": "2026-12-01"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"successfully saved" in response.data.lower()

    # Verify the item was saved in the database
    with app.app_context():
        item = Item.query.filter_by(
            title="Black Backpack"
        ).first()

        assert item is not None
        assert item.report_type == "Lost"
        assert item.category == "Bags"
        assert item.location == "University Library"

def test_create_found_item_report(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "founduser",
            "email": "found@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "found@example.com",
            "password": "Password123!"
        }
    )

    # Submit a found-item report
    response = client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Silver Watch",
            "category": "Accessories",
            "description": "A silver watch found near the cafeteria.",
            "color": "Silver",
            "location": "University Cafeteria",
            "event_date": "2026-12-02"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"successfully saved" in response.data.lower()

    # Verify the item was saved
    with app.app_context():
        item = Item.query.filter_by(
            title="Silver Watch"
        ).first()

        assert item is not None
        assert item.report_type == "Found"
        assert item.category == "Accessories"
        assert item.color == "Silver"

def test_report_with_missing_fields(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "incompleteuser",
            "email": "incomplete@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "incomplete@example.com",
            "password": "Password123!"
        }
    )

    # Submit a report without a title
    response = client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "",
            "category": "Bags",
            "description": "A missing backpack.",
            "color": "Black",
            "location": "University",
            "event_date": "2026-12-02"
        }
    )

    assert response.status_code == 200
    assert b"Please complete all required fields" in response.data

    # Verify that no item was saved
    with app.app_context():
        item = Item.query.filter_by(
            title="A missing backpack."
        ).first()

        assert item is None

def test_report_with_invalid_type(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "invalidtypeuser",
            "email": "invalidtype@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "invalidtype@example.com",
            "password": "Password123!"
        }
    )

    # Submit an invalid report type
    response = client.post(
        "/report",
        data={
            "report_type": "Stolen",
            "title": "Blue Wallet",
            "category": "Accessories",
            "description": "A blue wallet.",
            "color": "Blue",
            "location": "Library",
            "event_date": "2026-12-02"
        }
    )

    assert response.status_code == 200
    assert b"Please select a valid report type" in response.data

    # Verify no item was saved
    with app.app_context():
        item = Item.query.filter_by(
            title="Blue Wallet"
        ).first()

        assert item is None

def test_report_with_invalid_date(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "invaliddateuser",
            "email": "invaliddate@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "invaliddate@example.com",
            "password": "Password123!"
        }
    )

    # Submit a report with an invalid date
    response = client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Red Phone",
            "category": "Electronics",
            "description": "A red phone.",
            "color": "Red",
            "location": "Campus",
            "event_date": "not-a-date"
        }
    )

    assert response.status_code == 200
    assert b"Please enter a valid date" in response.data

    # Verify no item was saved
    with app.app_context():
        item = Item.query.filter_by(
            title="Red Phone"
        ).first()

        assert item is None

def test_report_with_invalid_image(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "imageuser",
            "email": "image@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "image@example.com",
            "password": "Password123!"
        }
    )

    # Submit a report with an unsupported image
    response = client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Black Laptop",
            "category": "Electronics",
            "description": "A black laptop.",
            "color": "Black",
            "location": "Library",
            "event_date": "2026-12-02",
            "image": (
                BytesIO(b"fake image content"),
                "document.pdf"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Invalid image format" in response.data

    # Verify no item was saved
    with app.app_context():
        item = Item.query.filter_by(
            title="Black Laptop"
        ).first()

        assert item is None

def test_user_cannot_edit_another_users_item(client, app):

    # Register the first user
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in as the first user
    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create an item owned by the first user
    response = client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Owner's Laptop",
            "category": "Electronics",
            "description": "A black laptop.",
            "color": "Black",
            "location": "Library",
            "event_date": "2026-12-02"
        }
    )

    assert response.status_code == 200

    # Get the item's ID
    with app.app_context():
        item = Item.query.filter_by(
            title="Owner's Laptop"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the first user
    client.get("/logout")

    # Register a second user
    client.post(
        "/register",
        data={
            "username": "anotheruser",
            "email": "another@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in as the second user
    client.post(
        "/login",
        data={
            "email": "another@example.com",
            "password": "Password123!"
        }
    )

    # Try to edit the first user's item
    response = client.get(f"/items/{item_id}/edit")

    assert response.status_code == 403
    assert b"not allowed to edit" in response.data.lower()

    # Verify the original item was not changed
    with app.app_context():
        item = db.session.get(Item, item_id)

        assert item.title == "Owner's Laptop"

def test_user_can_edit_own_item(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "edituser",
            "email": "edit@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "edit@example.com",
            "password": "Password123!"
        }
    )

    # Create an item
    client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Old Laptop",
            "category": "Electronics",
            "description": "An old laptop.",
            "color": "Black",
            "location": "Library",
            "event_date": "2026-12-02"
        }
    )

    # Retrieve its ID
    with app.app_context():
        item = Item.query.filter_by(
            title="Old Laptop"
        ).first()

        assert item is not None
        item_id = item.id

    # Edit the item
    response = client.post(
        f"/items/{item_id}/edit",
        data={
            "report_type": "Lost",
            "title": "Updated Laptop",
            "category": "Electronics",
            "description": "An updated laptop description.",
            "color": "Silver",
            "location": "Main Library",
            "event_date": "2026-12-03"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    # Verify the database was updated
    with app.app_context():
        updated_item = db.session.get(Item, item_id)

        assert updated_item.title == "Updated Laptop"
        assert updated_item.color == "Silver"
        assert updated_item.location == "Main Library"

def test_user_can_delete_own_item(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "deleteuser",
            "email": "delete@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "delete@example.com",
            "password": "Password123!"
        }
    )

    # Create an item
    client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Phone to Delete",
            "category": "Electronics",
            "description": "A black phone.",
            "color": "Black",
            "location": "University",
            "event_date": "2026-12-02"
        }
    )

    # Retrieve the item's ID
    with app.app_context():
        item = Item.query.filter_by(
            title="Phone to Delete"
        ).first()

        assert item is not None
        item_id = item.id

    # Delete the item
    response = client.post(
        f"/items/{item_id}/delete",
        follow_redirects=True
    )

    assert response.status_code == 200

    # Verify the item was deleted
    with app.app_context():
        deleted_item = db.session.get(Item, item_id)

        assert deleted_item is None

def test_user_cannot_delete_another_users_item(client, app):

    # Register the owner
    client.post(
        "/register",
        data={
            "username": "deleteowner",
            "email": "deleteowner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in as the owner
    client.post(
        "/login",
        data={
            "email": "deleteowner@example.com",
            "password": "Password123!"
        }
    )

    # Create an item
    client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Protected Phone",
            "category": "Electronics",
            "description": "A protected phone.",
            "color": "Black",
            "location": "Library",
            "event_date": "2026-12-02"
        }
    )

    # Get the item's ID
    with app.app_context():
        item = Item.query.filter_by(
            title="Protected Phone"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # Register another user
    client.post(
        "/register",
        data={
            "username": "deleteattacker",
            "email": "attacker@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in as the second user
    client.post(
        "/login",
        data={
            "email": "attacker@example.com",
            "password": "Password123!"
        }
    )

    # Attempt to delete the owner's item
    response = client.post(
        f"/items/{item_id}/delete"
    )

    assert response.status_code == 403
    assert b"not allowed to delete" in response.data.lower()

    # Verify the item still exists
    with app.app_context():
        protected_item = db.session.get(Item, item_id)

        assert protected_item is not None
        assert protected_item.title == "Protected Phone"

def test_user_can_submit_claim(client, app):

    # Register the owner
    client.post(
        "/register",
        data={
            "username": "itemowner",
            "email": "itemowner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in as the owner
    client.post(
        "/login",
        data={
            "email": "itemowner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Silver Watch",
            "category": "Accessories",
            "description": "A silver watch.",
            "color": "Silver",
            "location": "University",
            "event_date": "2026-12-02"
        }
    )

    # Retrieve the item's ID
    with app.app_context():
        item = Item.query.filter_by(
            title="Silver Watch"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # Register the claimant
    client.post(
        "/register",
        data={
            "username": "claimant",
            "email": "claimant@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in as the claimant
    client.post(
        "/login",
        data={
            "email": "claimant@example.com",
            "password": "Password123!"
        }
    )

    # Submit an ownership claim
    response = client.post(
        f"/items/{item_id}/claim",
        data={
            "message": "The watch has a small scratch on the back."
        }
    )

    assert response.status_code == 302

    # Verify the claim was saved
    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is not None
        assert claim.message == "The watch has a small scratch on the back."
        assert claim.status == "Pending"

        assert claim.item.status == "Open"

def test_user_cannot_claim_own_item(client, app):

    # Register and log in
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Black Wallet",
            "category": "Accessories",
            "description": "A black wallet.",
            "color": "Black",
            "location": "Library",
            "event_date": "2026-12-02"
        }
    )

    # Get the item ID
    with app.app_context():
        item = Item.query.filter_by(
            title="Black Wallet"
        ).first()

        assert item is not None
        item_id = item.id

    # Try to claim the owner's own item
    response = client.post(
        f"/items/{item_id}/claim",
        data={
            "message": "This is my wallet."
        }
    )

    assert response.status_code == 403

    # Verify no claim was created
    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is None

def test_user_cannot_submit_duplicate_claim(client, app):

    # Register the item owner
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Blue Backpack",
            "category": "Bags",
            "description": "A blue backpack.",
            "color": "Blue",
            "location": "Campus",
            "event_date": "2026-12-02"
        }
    )

    with app.app_context():
        item = Item.query.filter_by(
            title="Blue Backpack"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # Register and log in as the claimant
    client.post(
        "/register",
        data={
            "username": "claimant",
            "email": "claimant@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant@example.com",
            "password": "Password123!"
        }
    )

    claim_data = {
        "message": "My backpack has a unique keychain."
    }

    # First claim should succeed
    first_response = client.post(
        f"/items/{item_id}/claim",
        data=claim_data
    )

    assert first_response.status_code == 302

    # Second claim should be rejected as a duplicate
    second_response = client.post(
        f"/items/{item_id}/claim",
        data=claim_data
    )

    assert second_response.status_code == 302

    # Verify only one claim exists
    with app.app_context():
        claims = Claim.query.filter_by(
            item_id=item_id
        ).all()

        assert len(claims) == 1
        assert claims[0].status == "Pending"

def test_unauthenticated_user_cannot_submit_claim(client, app):

    # Create a user and a found item
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Red Phone",
            "category": "Electronics",
            "description": "A red phone.",
            "color": "Red",
            "location": "Cafeteria",
            "event_date": "2026-12-02"
        }
    )

    with app.app_context():
        item = Item.query.filter_by(
            title="Red Phone"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out
    client.get("/logout")

    # Try submitting a claim without logging in
    response = client.post(
        f"/items/{item_id}/claim",
        data={
            "message": "This is my phone."
        }
    )

    # login_required should redirect to login
    assert response.status_code == 302
    assert "/login" in response.location

    # Verify no claim was created
    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is None

def test_claim_requires_message(client, app):

    # Register and log in as the owner
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Silver Ring",
            "category": "Accessories",
            "description": "A silver ring.",
            "color": "Silver",
            "location": "Library",
            "event_date": "2026-12-02"
        }
    )

    with app.app_context():
        item = Item.query.filter_by(
            title="Silver Ring"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # Register and log in as another user
    client.post(
        "/register",
        data={
            "username": "claimant",
            "email": "claimant@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant@example.com",
            "password": "Password123!"
        }
    )

    # Submit a claim with an empty message
    response = client.post(
        f"/items/{item_id}/claim",
        data={"message": "   "}
    )

    assert response.status_code == 400

    # Verify no claim was created
    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is None

def test_user_cannot_claim_lost_item(client, app):

    # Register and log in
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a Lost item
    client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Lost Laptop",
            "category": "Electronics",
            "description": "A black laptop.",
            "color": "Black",
            "location": "University",
            "event_date": "2026-12-02"
        }
    )

    with app.app_context():
        item = Item.query.filter_by(
            title="Lost Laptop"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # Register and log in as another user
    client.post(
        "/register",
        data={
            "username": "claimant",
            "email": "claimant@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant@example.com",
            "password": "Password123!"
        }
    )

    # Try to claim the Lost item
    response = client.post(
        f"/items/{item_id}/claim",
        data={
            "message": "This is my laptop."
        }
    )

    assert response.status_code == 400

    # Verify no claim was created
    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is None

def test_user_cannot_claim_closed_item(client, app):

    # Register and log in as the owner
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Green Backpack",
            "category": "Bags",
            "description": "A green backpack.",
            "color": "Green",
            "location": "Campus",
            "event_date": "2026-12-02"
        }
    )

    # Close the item
    with app.app_context():
        item = Item.query.filter_by(
            title="Green Backpack"
        ).first()

        assert item is not None
        item.status = "Claimed"
        item_id = item.id
        db.session.commit()

    # Log out the owner
    client.get("/logout")

    # Register and log in as another user
    client.post(
        "/register",
        data={
            "username": "claimant",
            "email": "claimant@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant@example.com",
            "password": "Password123!"
        }
    )

    # Try to claim the closed item
    response = client.post(
        f"/items/{item_id}/claim",
        data={
            "message": "This is my backpack."
        }
    )

    # Closed items redirect back to item details
    assert response.status_code == 302

    # Verify no claim was created
    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is None

def test_owner_can_accept_claim(client, app):

    # Register the item owner
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Silver Watch",
            "category": "Accessories",
            "description": "A silver watch.",
            "color": "Silver",
            "location": "University",
            "event_date": "2026-12-02"
        }
    )

    with app.app_context():
        item = Item.query.filter_by(
            title="Silver Watch"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # Register and log in as the claimant
    client.post(
        "/register",
        data={
            "username": "claimant",
            "email": "claimant@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant@example.com",
            "password": "Password123!"
        }
    )

    # Submit a claim
    client.post(
        f"/items/{item_id}/claim",
        data={
            "message": "My watch has a small scratch on the back."
        }
    )

    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is not None
        claim_id = claim.id

    # Log out the claimant and log back in as the owner
    client.get("/logout")

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Accept the claim
    response = client.post(
        f"/claims/{claim_id}/accept"
    )

    assert response.status_code == 302

    # Verify the claim and item statuses
    with app.app_context():
        claim = db.session.get(Claim, claim_id)
        item = db.session.get(Item, item_id)

        assert claim.status == "Accepted"
        assert item.status == "Claimed"

def test_owner_can_reject_claim(client, app):

    # Register the item owner
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Black Headphones",
            "category": "Electronics",
            "description": "Black wireless headphones.",
            "color": "Black",
            "location": "Library",
            "event_date": "2026-12-02"
        }
    )

    with app.app_context():
        item = Item.query.filter_by(
            title="Black Headphones"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # Register and log in as the claimant
    client.post(
        "/register",
        data={
            "username": "claimant",
            "email": "claimant@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant@example.com",
            "password": "Password123!"
        }
    )

    # Submit a claim
    client.post(
        f"/items/{item_id}/claim",
        data={
            "message": "My headphones have a unique mark."
        }
    )

    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is not None
        claim_id = claim.id

    # Log out the claimant and log back in as the owner
    client.get("/logout")

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Reject the claim
    response = client.post(
        f"/claims/{claim_id}/reject"
    )

    assert response.status_code == 302

    # Verify the claim and item statuses
    with app.app_context():
        claim = db.session.get(Claim, claim_id)
        item = db.session.get(Item, item_id)

        assert claim.status == "Rejected"
        assert item.status == "Open"

def test_other_user_cannot_review_claim(client, app):

    # Register the item owner
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Blue Phone",
            "category": "Electronics",
            "description": "A blue phone.",
            "color": "Blue",
            "location": "University",
            "event_date": "2026-12-02"
        }
    )

    with app.app_context():
        item = Item.query.filter_by(
            title="Blue Phone"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # Register and log in as the claimant
    client.post(
        "/register",
        data={
            "username": "claimant",
            "email": "claimant@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant@example.com",
            "password": "Password123!"
        }
    )

    # Submit a claim
    client.post(
        f"/items/{item_id}/claim",
        data={
            "message": "My phone has a unique mark."
        }
    )

    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is not None
        claim_id = claim.id

    # Try to accept the claim as the claimant
    response = client.post(
        f"/claims/{claim_id}/accept"
    )

    assert response.status_code == 403

    # Verify nothing changed
    with app.app_context():
        claim = db.session.get(Claim, claim_id)
        item = db.session.get(Item, item_id)

        assert claim.status == "Pending"
        assert item.status == "Open"

def test_invalid_claim_review_action(client, app):

    # Register the owner
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Silver Bracelet",
            "category": "Accessories",
            "description": "A silver bracelet.",
            "color": "Silver",
            "location": "Campus",
            "event_date": "2026-12-02"
        }
    )

    with app.app_context():
        item = Item.query.filter_by(
            title="Silver Bracelet"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # Register the claimant
    client.post(
        "/register",
        data={
            "username": "claimant",
            "email": "claimant@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant@example.com",
            "password": "Password123!"
        }
    )

    # Submit a claim
    client.post(
        f"/items/{item_id}/claim",
        data={
            "message": "My bracelet has a unique engraving."
        }
    )

    with app.app_context():
        claim = Claim.query.filter_by(
            item_id=item_id
        ).first()

        assert claim is not None
        claim_id = claim.id

    # Log out and log back in as the owner
    client.get("/logout")

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Try an invalid review action
    response = client.post(
        f"/claims/{claim_id}/invalid"
    )

    assert response.status_code == 400

    # Verify nothing changed
    with app.app_context():
        claim = db.session.get(Claim, claim_id)
        item = db.session.get(Item, item_id)

        assert claim.status == "Pending"
        assert item.status == "Open"

def test_accepting_claim_rejects_other_pending_claims(client, app):

    # Register the item owner
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Create a found item
    client.post(
        "/report",
        data={
            "report_type": "Found",
            "title": "Brown Leather Bag",
            "category": "Bags",
            "description": "A brown leather bag.",
            "color": "Brown",
            "location": "University",
            "event_date": "2026-12-02"
        }
    )

    with app.app_context():
        item = Item.query.filter_by(
            title="Brown Leather Bag"
        ).first()

        assert item is not None
        item_id = item.id

    # Log out the owner
    client.get("/logout")

    # First claimant
    client.post(
        "/register",
        data={
            "username": "claimant1",
            "email": "claimant1@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant1@example.com",
            "password": "Password123!"
        }
    )

    client.post(
        f"/items/{item_id}/claim",
        data={"message": "My bag has a special keychain."}
    )

    # Second claimant
    client.get("/logout")

    client.post(
        "/register",
        data={
            "username": "claimant2",
            "email": "claimant2@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "claimant2@example.com",
            "password": "Password123!"
        }
    )

    client.post(
        f"/items/{item_id}/claim",
        data={"message": "My bag has a hidden pocket."}
    )

    # Retrieve both claims
    with app.app_context():
        claims = Claim.query.filter_by(
            item_id=item_id
        ).order_by(Claim.id).all()

        assert len(claims) == 2

        accepted_claim_id = claims[0].id
        rejected_claim_id = claims[1].id

    # Log out the second claimant and log in as the owner
    client.get("/logout")

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Owner accepts the first claim
    response = client.post(
        f"/claims/{accepted_claim_id}/accept"
    )

    assert response.status_code == 302

    # Verify all statuses
    with app.app_context():
        accepted_claim = db.session.get(
            Claim, accepted_claim_id
        )

        rejected_claim = db.session.get(
            Claim, rejected_claim_id
        )

        item = db.session.get(Item, item_id)

        assert accepted_claim.status == "Accepted"
        assert rejected_claim.status == "Rejected"
        assert item.status == "Claimed"

def test_review_nonexistent_claim_returns_404(client):

    # Register and log in
    client.post(
        "/register",
        data={
            "username": "owner",
            "email": "owner@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    client.post(
        "/login",
        data={
            "email": "owner@example.com",
            "password": "Password123!"
        }
    )

    # Try to review a nonexistent claim
    response = client.post("/claims/99999/accept")

    assert response.status_code == 404


def test_report_rejects_fake_jpeg_image(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "fakeimageuser",
            "email": "fakeimage@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "fakeimage@example.com",
            "password": "Password123!"
        }
    )

    # Submit fake image content with a .jpg extension
    response = client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Fake Image Test",
            "category": "Electronics",
            "description": "Testing fake image rejection.",
            "color": "Black",
            "location": "Library",
            "event_date": "2026-12-02",
            "image": (
                BytesIO(b"This is not a real image"),
                "fake.jpg"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Invalid image format" in response.data

    # Verify no item was saved
    with app.app_context():
        item = Item.query.filter_by(
            title="Fake Image Test"
        ).first()

        assert item is None


def test_report_accepts_valid_jpeg_image(client, app):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "validimageuser",
            "email": "validimage@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "validimage@example.com",
            "password": "Password123!"
        }
    )

    # Generate a genuine JPEG image in memory
    image_bytes = BytesIO()

    image = Image.new("RGB", (100, 100), color="red")
    image.save(image_bytes, format="JPEG")
    image_bytes.seek(0)

    # Submit the report
    response = client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Valid JPEG Test",
            "category": "Electronics",
            "description": "Testing valid JPEG upload.",
            "color": "Red",
            "location": "Library",
            "event_date": "2026-12-02",
            "image": (
                image_bytes,
                "valid.jpg"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Your report was successfully saved!" in response.data

    # Verify the item was saved with an image filename
    with app.app_context():
        item = Item.query.filter_by(
            title="Valid JPEG Test"
        ).first()

        assert item is not None
        assert item.image_filename is not None
        assert item.image_filename.endswith(".jpg")


def test_report_rejects_mismatched_image_extension(client):

    # Register a user
    client.post(
        "/register",
        data={
            "username": "mismatchuser",
            "email": "mismatch@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!"
        }
    )

    # Log in
    client.post(
        "/login",
        data={
            "email": "mismatch@example.com",
            "password": "Password123!"
        }
    )

    # Generate a real PNG image
    image_bytes = BytesIO()
    image = Image.new("RGB", (100, 100), color="blue")
    image.save(image_bytes, format="PNG")
    image_bytes.seek(0)

    # Give the PNG image a JPEG extension
    response = client.post(
        "/report",
        data={
            "report_type": "Lost",
            "title": "Mismatched Image Test",
            "category": "Electronics",
            "description": "Testing extension mismatch.",
            "color": "Blue",
            "location": "Library",
            "event_date": "2026-12-02",
            "image": (
                image_bytes,
                "wrong.jpg"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 200
    assert b"Invalid image format" in response.data

