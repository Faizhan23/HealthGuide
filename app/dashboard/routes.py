from datetime import datetime, time, timedelta, timezone

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.models.logs import ExerciseLog, MealLog, SleepLog, WaterLog
from app.services.health_score import calculate_health_score

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


def _today_start_utc():
    now = datetime.now(timezone.utc)
    return datetime.combine(now.date(), time.min, tzinfo=timezone.utc)


@dashboard_bp.route('/')
@login_required
def index():
 
    if current_user.health_profile is None:
        return redirect(url_for('profile.setup'))

    profile = current_user.health_profile
    today_start = _today_start_utc()

    todays_meals = MealLog.query.filter(
        MealLog.user_id == current_user.id, MealLog.logged_at >= today_start
    ).all()
    calories_consumed = sum(m.calories for m in todays_meals)

    todays_exercise = ExerciseLog.query.filter(
        ExerciseLog.user_id == current_user.id, ExerciseLog.logged_at >= today_start
    ).all()
    calories_burned = round(sum(e.calories_burned for e in todays_exercise), 1)
    exercise_minutes = sum(e.duration_minutes for e in todays_exercise)

    todays_water = WaterLog.query.filter(
        WaterLog.user_id == current_user.id, WaterLog.logged_at >= today_start
    ).all()
    water_consumed = sum(w.amount_ml for w in todays_water)
    water_target = profile.daily_water_target_ml or 0
    hydration_percentage = (
        round((water_consumed / water_target) * 100, 1) if water_target > 0 else 0
    )

    latest_sleep = (
        SleepLog.query.filter_by(user_id=current_user.id)
        .order_by(SleepLog.logged_at.desc())
        .first()
    )

    net_calorie_balance = round(calories_consumed - calories_burned, 1)

    recent_meals = (
        MealLog.query.filter_by(user_id=current_user.id)
        .order_by(MealLog.logged_at.desc())
        .limit(5)
        .all()
    )
    recent_exercise = (
        ExerciseLog.query.filter_by(user_id=current_user.id)
        .order_by(ExerciseLog.logged_at.desc())
        .limit(5)
        .all()
    )

    score, breakdown = calculate_health_score(
        bmi_category=profile.bmi_category,
        calories_consumed=calories_consumed if todays_meals else None,
        calorie_target=profile.daily_calorie_target,
        water_ml=water_consumed if todays_water else None,
        water_target_ml=water_target,
        sleep_quality=latest_sleep.sleep_quality if latest_sleep else None,
        exercise_minutes=exercise_minutes if todays_exercise else None,
    )

    seven_days_ago = today_start - timedelta(days=6)
    week_meals = MealLog.query.filter(
        MealLog.user_id == current_user.id, MealLog.logged_at >= seven_days_ago
    ).all()
    daily_calories = {}
    for i in range(7):
        day = (seven_days_ago + timedelta(days=i)).date()
        daily_calories[day.isoformat()] = 0
    for m in week_meals:
        day_key = m.logged_at.date().isoformat()
        if day_key in daily_calories:
            daily_calories[day_key] += m.calories
    chart_labels = list(daily_calories.keys())
    chart_values = list(daily_calories.values())

    return render_template(
        'dashboard/index.html',
        profile=profile,
        calories_consumed=calories_consumed,
        calories_burned=calories_burned,
        net_calorie_balance=net_calorie_balance,
        water_consumed=water_consumed,
        water_target=water_target,
        hydration_percentage=hydration_percentage,
        latest_sleep=latest_sleep,
        health_score=score,
        score_breakdown=breakdown,
        recent_meals=recent_meals,
        recent_exercise=recent_exercise,
        chart_labels=chart_labels,
        chart_values=chart_values,
    )
