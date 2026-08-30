"""
Daily logging models for HealthGuide (Stage 1).

Each model follows the same style as app/models/health_profile.py: plain
db.Column declarations, a foreign key to users.id, and an indexed
(user_id, logged_at) pair since every query pattern in this app is
"this user's entries, most recent first / within a date range".
"""
from datetime import datetime, timezone

from app.extensions import db


def _utcnow():
    return datetime.now(timezone.utc)


class MealLog(db.Model):
    """A single food entry logged by a user (Stage 2 — Meal Logger)."""

    __tablename__ = 'meal_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    meal_type = db.Column(db.String(20), nullable=False)  # breakfast | lunch | dinner | snack
    food_name = db.Column(db.String(150), nullable=False)
    portion = db.Column(db.String(100), nullable=False)
    calories = db.Column(db.Integer, nullable=False)

    logged_at = db.Column(db.DateTime, default=_utcnow, nullable=False, index=True)

    user = db.relationship('User', backref=db.backref('meal_logs', cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<MealLog id={self.id} user_id={self.user_id} {self.meal_type}={self.calories}kcal>'


class WaterLog(db.Model):
    """A single water intake entry (Stage 3 — Water Logger)."""

    __tablename__ = 'water_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    amount_ml = db.Column(db.Integer, nullable=False)

    logged_at = db.Column(db.DateTime, default=_utcnow, nullable=False, index=True)

    user = db.relationship('User', backref=db.backref('water_logs', cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<WaterLog id={self.id} user_id={self.user_id} amount_ml={self.amount_ml}>'


class ExerciseLog(db.Model):
    """A single exercise session (Stage 4 — Exercise Logger)."""

    __tablename__ = 'exercise_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    exercise_type = db.Column(db.String(50), nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    calories_burned = db.Column(db.Float, nullable=False)

    logged_at = db.Column(db.DateTime, default=_utcnow, nullable=False, index=True)

    user = db.relationship('User', backref=db.backref('exercise_logs', cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<ExerciseLog id={self.id} user_id={self.user_id} {self.exercise_type}={self.duration_minutes}min>'


class SleepLog(db.Model):
    """A single night's sleep entry (Stage 5 — Sleep Logger)."""

    __tablename__ = 'sleep_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    hours_slept = db.Column(db.Float, nullable=False)
    sleep_quality = db.Column(db.String(20), nullable=False)  # Poor | Fair | Good | Excellent

    logged_at = db.Column(db.DateTime, default=_utcnow, nullable=False, index=True)

    user = db.relationship('User', backref=db.backref('sleep_logs', cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<SleepLog id={self.id} user_id={self.user_id} hours={self.hours_slept} quality={self.sleep_quality}>'


class WeightLog(db.Model):
    """A single body-weight measurement, used by the Progress Tracker and
    TrendMetric (Stage 11 / Stage 14)."""

    __tablename__ = 'weight_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    weight_kg = db.Column(db.Float, nullable=False)

    logged_at = db.Column(db.DateTime, default=_utcnow, nullable=False, index=True)

    user = db.relationship('User', backref=db.backref('weight_logs', cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<WeightLog id={self.id} user_id={self.user_id} weight_kg={self.weight_kg}>'
