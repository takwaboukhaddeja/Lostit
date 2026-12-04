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



