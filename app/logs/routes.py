from datetime import datetime, time, timezone

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.logs.forms import (
    ExerciseLogForm,
    MealLogForm,
    SleepLogForm,
    WaterLogForm,
    WeightLogForm,
)
from app.models.logs import ExerciseLog, MealLog, SleepLog, WaterLog, WeightLog
from app.services.exercise_calc import EXERCISE_TYPE_LABELS, calculate_calories_burned
from app.services.sleep_calc import classify_sleep

logs_bp = Blueprint('logs', __name__, url_prefix='/logs')


def _today_start_utc():
    """Start of 'today' in UTC as a naive-safe boundary for filtering logs.
    Simpler than per-user timezone handling, which the profile doesn't
    currently capture; documented as a known simplification."""
    now = datetime.now(timezone.utc)
    return datetime.combine(now.date(), time.min, tzinfo=timezone.utc)


def _require_profile():
    """Every logger needs weight (exercise calc) or targets (water) from the
    health profile, so redirect to setup if it doesn't exist yet."""
    if current_user.health_profile is None:
        flash('Please complete your health profile first.', 'info')
        return redirect(url_for('profile.setup'))
    return None


# ----------------------------------------------------------------------------
# Meal Logger (Stage 2)
# ----------------------------------------------------------------------------
@logs_bp.route('/meals', methods=['GET', 'POST'])
@login_required
def meals():
    form = MealLogForm()
    if form.validate_on_submit():
        entry = MealLog(
            user_id=current_user.id,
            meal_type=form.meal_type.data,
            food_name=form.food_name.data.strip(),
            portion=form.portion.data.strip(),
            calories=form.calories.data,
        )
        db.session.add(entry)
        db.session.commit()
        flash('Meal logged.', 'success')
        return redirect(url_for('logs.meals'))

    today_start = _today_start_utc()
    todays_meals = (
        MealLog.query.filter(MealLog.user_id == current_user.id, MealLog.logged_at >= today_start)
        .order_by(MealLog.logged_at.desc())
        .all()
    )
    todays_total_calories = sum(m.calories for m in todays_meals)

    return render_template(
        'logs/meals.html',
        form=form,
        todays_meals=todays_meals,
        todays_total_calories=todays_total_calories,
    )


# ----------------------------------------------------------------------------
# Water Logger (Stage 3)
# ----------------------------------------------------------------------------
@logs_bp.route('/water', methods=['GET', 'POST'])
@login_required
def water():
    redirect_resp = _require_profile()
    if redirect_resp:
        return redirect_resp

    form = WaterLogForm()
    if form.validate_on_submit():
        entry = WaterLog(user_id=current_user.id, amount_ml=form.amount_ml.data)
        db.session.add(entry)
        db.session.commit()
        flash('Water intake logged.', 'success')
        return redirect(url_for('logs.water'))

    today_start = _today_start_utc()
    todays_entries = (
        WaterLog.query.filter(WaterLog.user_id == current_user.id, WaterLog.logged_at >= today_start)
        .order_by(WaterLog.logged_at.desc())
        .all()
    )
    todays_total_ml = sum(w.amount_ml for w in todays_entries)

    # Use the actual profile's personalized target — never a hard-coded universal one.
    target_ml = current_user.health_profile.daily_water_target_ml or 0
    hydration_percentage = round((todays_total_ml / target_ml) * 100, 1) if target_ml > 0 else 0

    return render_template(
        'logs/water.html',
        form=form,
        todays_entries=todays_entries,
        todays_total_ml=todays_total_ml,
        target_ml=target_ml,
        hydration_percentage=hydration_percentage,
    )


# ----------------------------------------------------------------------------
# Exercise Logger (Stage 4)
# ----------------------------------------------------------------------------
@logs_bp.route('/exercise', methods=['GET', 'POST'])
@login_required
def exercise():
    redirect_resp = _require_profile()
    if redirect_resp:
        return redirect_resp

    form = ExerciseLogForm()
    if form.validate_on_submit():
        weight_kg = current_user.health_profile.weight_kg
        calories_burned = calculate_calories_burned(
            exercise_type=form.exercise_type.data,
            duration_minutes=form.duration_minutes.data,
            weight_kg=weight_kg,
        )
        entry = ExerciseLog(
            user_id=current_user.id,
            exercise_type=form.exercise_type.data,
            duration_minutes=form.duration_minutes.data,
            calories_burned=calories_burned,
        )
        db.session.add(entry)
        db.session.commit()
        flash(f'Exercise logged — approximately {calories_burned:.0f} kcal burned.', 'success')
        return redirect(url_for('logs.exercise'))

    today_start = _today_start_utc()
    todays_sessions = (
        ExerciseLog.query.filter(
            ExerciseLog.user_id == current_user.id, ExerciseLog.logged_at >= today_start
        )
        .order_by(ExerciseLog.logged_at.desc())
        .all()
    )
    todays_total_burned = round(sum(e.calories_burned for e in todays_sessions), 1)

    return render_template(
        'logs/exercise.html',
        form=form,
        todays_sessions=todays_sessions,
        todays_total_burned=todays_total_burned,
        type_labels=EXERCISE_TYPE_LABELS,
    )


# ----------------------------------------------------------------------------
# Sleep Logger (Stage 5)
# ----------------------------------------------------------------------------
@logs_bp.route('/sleep', methods=['GET', 'POST'])
@login_required
def sleep():
    form = SleepLogForm()
    if form.validate_on_submit():
        entry = SleepLog(
            user_id=current_user.id,
            hours_slept=form.hours_slept.data,
            sleep_quality=classify_sleep(form.hours_slept.data),
        )
        db.session.add(entry)
        db.session.commit()
        flash(f'Sleep logged — {entry.sleep_quality}.', 'success')
        return redirect(url_for('logs.sleep'))

    recent_logs = (
        SleepLog.query.filter_by(user_id=current_user.id)
        .order_by(SleepLog.logged_at.desc())
        .limit(7)
        .all()
    )
    weekly_average = (
        round(sum(s.hours_slept for s in recent_logs) / len(recent_logs), 1) if recent_logs else None
    )

    return render_template(
        'logs/sleep.html',
        form=form,
        recent_logs=recent_logs,
        weekly_average=weekly_average,
    )


# ----------------------------------------------------------------------------
# Weight Logger (feeds Progress Tracker + TrendMetric)
# ----------------------------------------------------------------------------
@logs_bp.route('/weight', methods=['GET', 'POST'])
@login_required
def weight():
    form = WeightLogForm()
    if form.validate_on_submit():
        entry = WeightLog(user_id=current_user.id, weight_kg=form.weight_kg.data)
        db.session.add(entry)
        db.session.commit()
        flash('Weight logged.', 'success')
        return redirect(url_for('logs.weight'))

    recent_logs = (
        WeightLog.query.filter_by(user_id=current_user.id)
        .order_by(WeightLog.logged_at.desc())
        .limit(20)
        .all()
    )

    return render_template('logs/weight.html', form=form, recent_logs=recent_logs)
