from datetime import datetime, time, timezone

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.models.logs import ExerciseLog, MealLog, SleepLog, WaterLog
from app.services.suggestion_engine import generate_suggestions

suggestions_bp = Blueprint('suggestions', __name__, url_prefix='/suggestions')


def _today_start_utc():
    now = datetime.now(timezone.utc)
    return datetime.combine(now.date(), time.min, tzinfo=timezone.utc)


@suggestions_bp.route('/')
@login_required
def index():
    """Suggestion Feed (Stage 10). Every input is this user's own data only."""
    profile = current_user.health_profile
    today_start = _today_start_utc()

    water_ml = sum(
        w.amount_ml
        for w in WaterLog.query.filter(
            WaterLog.user_id == current_user.id, WaterLog.logged_at >= today_start
        ).all()
    )
    exercise_minutes = sum(
        e.duration_minutes
        for e in ExerciseLog.query.filter(
            ExerciseLog.user_id == current_user.id, ExerciseLog.logged_at >= today_start
        ).all()
    )
    calories_consumed = sum(
        m.calories
        for m in MealLog.query.filter(
            MealLog.user_id == current_user.id, MealLog.logged_at >= today_start
        ).all()
    )
    recent_sleep = [
        s.hours_slept
        for s in SleepLog.query.filter_by(user_id=current_user.id)
        .order_by(SleepLog.logged_at.desc())
        .limit(3)
        .all()
    ]

    suggestions = []
    if profile is not None:
        suggestions = generate_suggestions(
            water_ml=water_ml,
            water_target_ml=profile.daily_water_target_ml,
            recent_sleep_hours=recent_sleep,
            todays_exercise_minutes=exercise_minutes,
            calories_consumed=calories_consumed,
            calorie_target=profile.daily_calorie_target,
            health_conditions=profile.health_conditions,
            goal=profile.goal,
            bmi=profile.bmi,
        )

    return render_template('suggestions/index.html', suggestions=suggestions, profile=profile)
