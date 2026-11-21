
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-only-change-this-before-deployment"

    # Database configuration
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///lostit.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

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
