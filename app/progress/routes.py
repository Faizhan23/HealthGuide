from datetime import datetime, time, timedelta, timezone

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.models.logs import ExerciseLog, MealLog, SleepLog, WaterLog, WeightLog
from app.services.health_score import calculate_health_score
from app.services.trend_metric import forecast_weight

progress_bp = Blueprint('progress', __name__, url_prefix='/progress')


def _day_bounds_utc(date):
    start = datetime.combine(date, time.min, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    return start, end


@progress_bp.route('/')
@login_required
def index():
    """Progress Tracker (Stage 11). Handles zero, one, or many weight
    records without crashing."""
    profile = current_user.health_profile

    weight_logs = (
        WeightLog.query.filter_by(user_id=current_user.id)
        .order_by(WeightLog.logged_at.asc())
        .all()
    )

    weight_chart_labels = [w.logged_at.strftime('%b %d') for w in weight_logs]
    weight_chart_values = [w.weight_kg for w in weight_logs]

    total_weight_change = None
    if len(weight_logs) >= 2:
        total_weight_change = round(weight_logs[-1].weight_kg - weight_logs[0].weight_kg, 1)

    insufficient_weight_data = len(weight_logs) < 2

    # --- TrendMetric: 4-week linear regression weight forecast (Stage 14) ---
    trend = None
    if len(weight_logs) >= 5:
        trend = forecast_weight([(w.logged_at, w.weight_kg) for w in weight_logs])
    trend_insufficient_data = trend is None

    # --- HealthScore history: recompute the score for each of the last 14 days ---
    health_score_labels = []
    health_score_values = []
    if profile is not None:
        today = datetime.now(timezone.utc).date()
        for i in range(13, -1, -1):
            day = today - timedelta(days=i)
            start, end = _day_bounds_utc(day)

            day_meals = MealLog.query.filter(
                MealLog.user_id == current_user.id, MealLog.logged_at >= start, MealLog.logged_at < end
            ).all()
            day_water = WaterLog.query.filter(
                WaterLog.user_id == current_user.id, WaterLog.logged_at >= start, WaterLog.logged_at < end
            ).all()
            day_exercise = ExerciseLog.query.filter(
                ExerciseLog.user_id == current_user.id,
                ExerciseLog.logged_at >= start,
                ExerciseLog.logged_at < end,
            ).all()
            day_sleep = (
                SleepLog.query.filter(
                    SleepLog.user_id == current_user.id,
                    SleepLog.logged_at >= start,
                    SleepLog.logged_at < end,
                )
                .order_by(SleepLog.logged_at.desc())
                .first()
            )

            score, _ = calculate_health_score(
                bmi_category=profile.bmi_category,
                calories_consumed=sum(m.calories for m in day_meals) if day_meals else None,
                calorie_target=profile.daily_calorie_target,
                water_ml=sum(w.amount_ml for w in day_water) if day_water else None,
                water_target_ml=profile.daily_water_target_ml,
                sleep_quality=day_sleep.sleep_quality if day_sleep else None,
                exercise_minutes=sum(e.duration_minutes for e in day_exercise) if day_exercise else None,
            )
            if score is not None:
                health_score_labels.append(day.strftime('%b %d'))
                health_score_values.append(score)

    health_score_trend = None
    if len(health_score_values) >= 2:
        diff = health_score_values[-1] - health_score_values[0]
        health_score_trend = 'improving' if diff > 0 else ('declining' if diff < 0 else 'stable')

    return render_template(
        'progress/index.html',
        weight_logs=list(reversed(weight_logs))[:20],  # most recent first for the table
        weight_chart_labels=weight_chart_labels,
        weight_chart_values=weight_chart_values,
        total_weight_change=total_weight_change,
        insufficient_weight_data=insufficient_weight_data,
        health_score_labels=health_score_labels,
        health_score_values=health_score_values,
        health_score_trend=health_score_trend,
        trend=trend,
        trend_insufficient_data=trend_insufficient_data,
    )
