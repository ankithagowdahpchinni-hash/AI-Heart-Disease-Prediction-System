from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    predictions = db.relationship(
        "Prediction",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )


class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    age = db.Column(db.Integer)

    sex = db.Column(db.Integer)

    cp = db.Column(db.Integer)

    trestbps = db.Column(db.Integer)

    chol = db.Column(db.Integer)

    fbs = db.Column(db.Integer)

    restecg = db.Column(db.Integer)

    thalach = db.Column(db.Integer)

    exang = db.Column(db.Integer)

    oldpeak = db.Column(db.Float)

    slope = db.Column(db.Integer)

    ca = db.Column(db.Integer)

    thal = db.Column(db.Integer)

    prediction = db.Column(db.String(50))

    confidence = db.Column(db.Float)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )