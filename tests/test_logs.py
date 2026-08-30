from app.models import ExerciseLog, MealLog, WaterLog


def test_meal_logger_rejects_negative_calories(auth_client):
    resp = auth_client.post(
        '/logs/meals',
        data={'meal_type': 'lunch', 'food_name': 'Soup', 'portion': '1 bowl', 'calories': -50},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert MealLog.query.count() == 0


def test_meal_logger_rejects_missing_food_name(auth_client):
    resp = auth_client.post(
        '/logs/meals',
        data={'meal_type': 'lunch', 'food_name': '', 'portion': '1 bowl', 'calories': 400},
        follow_redirects=True,
    )
    assert MealLog.query.count() == 0


def test_meal_logger_accepts_valid_entry_and_totals_today(auth_client):
    auth_client.post(
        '/logs/meals',
        data={'meal_type': 'breakfast', 'food_name': 'Oats', 'portion': '1 bowl', 'calories': 250},
        follow_redirects=True,
    )
    resp = auth_client.post(
        '/logs/meals',
        data={'meal_type': 'lunch', 'food_name': 'Salad', 'portion': '1 plate', 'calories': 350},
        follow_redirects=True,
    )
    assert b'600' in resp.data  # today's total calories


def test_water_logger_rejects_negative_and_over_max(auth_client):
    resp = auth_client.post('/logs/water', data={'amount_ml': -1}, follow_redirects=True)
    assert WaterLog.query.count() == 0

    resp = auth_client.post('/logs/water', data={'amount_ml': 999999}, follow_redirects=True)
    assert WaterLog.query.count() == 0


def test_water_logger_uses_profile_target_not_hardcoded(auth_client, user_with_profile):
    """user_with_profile weighs 80kg -> target = 80 * 35 = 2800ml, per
    app/profile/utils.py's WATER_ML_PER_KG constant."""
    resp = auth_client.get('/logs/water')
    assert b'2800' in resp.data


def test_exercise_logger_computes_calories_from_profile_weight(auth_client, user_with_profile):
    resp = auth_client.post(
        '/logs/exercise',
        data={'exercise_type': 'running', 'duration_minutes': 30},
        follow_redirects=True,
    )
    entry = ExerciseLog.query.first()
    assert entry is not None
    # MET(running)=9.8 * 80kg * 0.5h = 392.0
    assert entry.calories_burned == 392.0


def test_exercise_logger_rejects_zero_duration(auth_client):
    auth_client.post(
        '/logs/exercise', data={'exercise_type': 'walking', 'duration_minutes': 0}, follow_redirects=True
    )
    assert ExerciseLog.query.count() == 0


def test_sleep_logger_classifies_boundaries_correctly(auth_client):
    cases = [(4, 'Poor'), (6, 'Fair'), (8, 'Good'), (9, 'Good'), (10, 'Excellent')]
    for hours, expected_quality in cases:
        resp = auth_client.post('/logs/sleep', data={'hours_slept': hours}, follow_redirects=True)
        assert expected_quality.encode() in resp.data


def test_weight_logger_rejects_unrealistic_values(auth_client):
    resp = auth_client.post('/logs/weight', data={'weight_kg': 5}, follow_redirects=True)
    from app.models import WeightLog

    assert WeightLog.query.count() == 0
