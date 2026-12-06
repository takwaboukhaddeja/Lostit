import os
from dotenv import load_dotenv
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-only-change-this-secret-before-deployment"
    )

    database_url = os.environ.get("DATABASE_URL", "sqlite:///lostit.db")
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    app.config.update(
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=os.environ.get("UPLOAD_FOLDER", "uploads"),
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,
        SMTP_HOST=os.environ.get("SMTP_HOST", ""),
        SMTP_PORT=int(os.environ.get("SMTP_PORT", "587")),
        SMTP_USERNAME=os.environ.get("SMTP_USERNAME", ""),
        SMTP_PASSWORD=os.environ.get("SMTP_PASSWORD", ""),
        SMTP_FROM_EMAIL=os.environ.get("SMTP_FROM_EMAIL", os.environ.get("SMTP_USERNAME", "")),
        SMTP_USE_TLS=os.environ.get("SMTP_USE_TLS", "true").lower() in {"1", "true", "yes", "on"},
        SMTP_USE_SSL=os.environ.get("SMTP_USE_SSL", "false").lower() in {"1", "true", "yes", "on"},
    )

    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)

    from app.routes import main
    app.register_blueprint(main)

    from app import models  # noqa: F401

    with app.app_context():
        db.create_all()

    return app
