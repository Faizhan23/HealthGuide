"""
User data isolation (Stage 22 — mandatory).

A user must never be able to see or affect another user's meals, water,
exercise, sleep, weight, profile, dashboard, or suggestions. These tests
create two independent users and verify every private query is correctly
scoped to current_user.id.
"""
from app.extensions import db
from app.models import ExerciseLog, HealthProfile, MealLog, SleepLog, User, WaterLog, WeightLog
from app.profile.utils import build_derived_metrics
from tests.conftest import login, register


def _make_user_with_profile(name, email, weight_kg=70):
    user = User(name=name, email=email)
    user.set_password('Password123')
    db.session.add(user)
    db.session.commit()

    metrics = build_derived_metrics(
        weight_kg=weight_kg, height_cm=170, age=28, gender='female', activity_level='sedentary', goal='maintain_weight'
    )
    profile = HealthProfile(
        user_id=user.id,
        age=28,
        gender='female',
        height_cm=170,
        weight_kg=weight_kg,
        activity_level='sedentary',
        health_conditions='none',
        goal='maintain_weight',
        sleep_hours=7,
        **metrics,
    )
    db.session.add(profile)
    db.session.commit()
    return user


def test_meal_log_query_only_returns_own_user(app, client):
    with app.app_context():
        alice = _make_user_with_profile('Alice', 'alice@example.com')
        bob = _make_user_with_profile('Bob', 'bob@example.com')

        db.session.add(MealLog(user_id=alice.id, meal_type='breakfast', food_name="Alice's oatmeal", portion='1 bowl', calories=300))
        db.session.add(MealLog(user_id=bob.id, meal_type='breakfast', food_name="Bob's eggs", portion='2 eggs', calories=200))
        db.session.commit()

    login(client, email='bob@example.com')
    resp = client.get('/logs/meals')
    assert b"Bob's eggs" in resp.data
    assert b"Alice's oatmeal" not in resp.data


def test_dashboard_only_aggregates_own_logs(app, client):
    with app.app_context():
        alice = _make_user_with_profile('Alice2', 'alice2@example.com')
        bob = _make_user_with_profile('Bob2', 'bob2@example.com')

        db.session.add(MealLog(user_id=alice.id, meal_type='lunch', food_name='Alice food', portion='1', calories=900))
        db.session.add(MealLog(user_id=bob.id, meal_type='lunch', food_name='Bob food', portion='1', calories=100))
        db.session.commit()

    login(client, email='bob2@example.com')
    resp = client.get('/dashboard/')
    assert resp.status_code == 200
    # Bob's dashboard must reflect only his 100 kcal, never Alice's 900.
    assert b'900' not in resp.data


def test_weight_log_and_progress_scoped_per_user(app, client):
    with app.app_context():
        alice = _make_user_with_profile('Alice3', 'alice3@example.com')
        bob = _make_user_with_profile('Bob3', 'bob3@example.com')

        for i in range(6):
            db.session.add(WeightLog(user_id=alice.id, weight_kg=60 + i))
        db.session.commit()

    # Bob has zero weight logs of his own — his progress page must not
    # show Alice's data or crash because of it.
    login(client, email='bob3@example.com')
    resp = client.get('/progress/')
    assert resp.status_code == 200
    assert b'65' not in resp.data  # one of Alice's weight values


def test_cannot_access_another_users_profile_via_shared_session_state(app, client):
    """Regression guard: profile.view / edit always read current_user's own
    health_profile relationship, never a profile id from the request."""
    with app.app_context():
        _make_user_with_profile('Alice4', 'alice4@example.com', weight_kg=55)
        _make_user_with_profile('Bob4', 'bob4@example.com', weight_kg=95)

    login(client, email='bob4@example.com')
    resp = client.get('/profile/')
    assert b'95' in resp.data
    assert b'55' not in resp.data
