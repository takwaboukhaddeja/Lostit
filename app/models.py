
from datetime import datetime
from app import db
from datetime import datetime, timezone


# USER MODEL
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    # Relationships
    items = db.relationship("Item", back_populates="owner")
    claims = db.relationship(
        "Claim",
        back_populates="claimant",
        foreign_keys="Claim.claimant_id"
    )


# ITEM MODEL
class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, nullable=False)
    color = db.Column(db.String(50))
    location = db.Column(db.String(150), nullable=False)

    report_type = db.Column(db.String(20), nullable=False)
    image_filename = db.Column(db.String(255))

    event_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), default="Open")

    created_at = db.Column(
    db.DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc)
)

    # Relationships
    owner = db.relationship("User", back_populates="items")
    claims = db.relationship(
        "Claim",
        back_populates="item",
        cascade="all, delete-orphan"
    )


# CLAIM MODEL
class Claim(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    item_id = db.Column(db.Integer, db.ForeignKey("item.id"), nullable=False)
    claimant_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default="Pending")

    created_at = db.Column(
    db.DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc)
)

    # Relationships
    item = db.relationship("Item", back_populates="claims")
    claimant = db.relationship("User", back_populates="claims")
