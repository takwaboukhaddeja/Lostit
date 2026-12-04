import pytest
from app.models import User
from app import create_app, db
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