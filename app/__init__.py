import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "temporary-development-key-change-me"
)


    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///lostit.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


    app.config["UPLOAD_FOLDER"] = "uploads"
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    if test_config is not None:
        app.config.update(test_config)

    # Initialize database
    db.init_app(app)

    # Register routes
    from app.routes import main
    app.register_blueprint(main)

    # Load models and create database tables
    from app import models

    with app.app_context():
        db.create_all()

    return app

create_app({
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite://"
})