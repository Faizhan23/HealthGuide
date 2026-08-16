from datetime import datetime, timezone

from app.extensions import db


class HealthProfile(db.Model):
    """One-time health profile captured per user, plus the metrics derived
    from it (BMI, BMR, daily calorie target, water target).

    Derived fields are recalculated and re-stored every time the profile is
    saved (see app/profile/routes.py) so the dashboard can read them
    directly without recomputing on every page load.
    """

    __tablename__ = 'health_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)

    # --- raw inputs, collected on the Health Profile Setup form ---
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(10), nullable=False)  # 'male' | 'female' | 'other'
    height_cm = db.Column(db.Float, nullable=False)
    weight_kg = db.Column(db.Float, nullable=False)
    activity_level = db.Column(db.String(20), nullable=False)
    # comma-separated slugs, e.g. "diabetes,hypertension" or "none"
    health_conditions = db.Column(db.String(255), nullable=True, default='none')
    goal = db.Column(db.String(20), nullable=False)  # lose_weight | maintain_weight | gain_muscle
    sleep_hours = db.Column(db.Float, nullable=False)

    # --- derived / calculated metrics ---
    bmi = db.Column(db.Float, nullable=True)
    bmi_category = db.Column(db.String(30), nullable=True)
    bmr = db.Column(db.Float, nullable=True)
    daily_calorie_target = db.Column(db.Float, nullable=True)
    daily_water_target_ml = db.Column(db.Integer, nullable=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    @property
    def health_conditions_list(self):
        """Convenience accessor: 'diabetes,hypertension' -> ['diabetes', 'hypertension']"""
        if not self.health_conditions:
            return ['none']
        return self.health_conditions.split(',')

    def __repr__(self):
        return f'<HealthProfile user_id={self.user_id} bmi={self.bmi}>'
