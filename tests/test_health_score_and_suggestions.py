from app.services.health_score import calculate_health_score
from app.services.suggestion_engine import generate_suggestions


# ---------------------------------------------------------------------------
# HealthScore (Stage 7)
# ---------------------------------------------------------------------------
def test_health_score_returns_none_with_zero_data():
    score, breakdown = calculate_health_score()
    assert score is None


def test_health_score_perfect_inputs_score_near_100():
    score, _ = calculate_health_score(
        bmi_category='Normal weight',
        calories_consumed=2000,
        calorie_target=2000,
        water_ml=2500,
        water_target_ml=2500,
        sleep_quality='Good',
        exercise_minutes=30,
    )
    assert score == 100


def test_health_score_is_clamped_between_0_and_100():
    score, _ = calculate_health_score(
        bmi_category='Obese',
        calories_consumed=6000,
        calorie_target=2000,
        water_ml=0,
        water_target_ml=2500,
        sleep_quality='Poor',
        exercise_minutes=0,
    )
    assert score is not None
    assert 0 <= score <= 100


def test_health_score_handles_partial_data_without_crashing():
    # Only hydration data available today — everything else missing.
    score, breakdown = calculate_health_score(water_ml=1000, water_target_ml=2000)
    assert score == 50
    assert breakdown['bmi'] is None


# ---------------------------------------------------------------------------
# Suggestion Engine (Stage 9 / Stage 10)
# ---------------------------------------------------------------------------
def test_low_hydration_triggers_reminder():
    suggestions = generate_suggestions(water_ml=500, water_target_ml=2500)
    categories = [s['category'] for s in suggestions]
    assert 'hydration' in categories


def test_sleep_below_six_hours_triggers_recommendation():
    suggestions = generate_suggestions(recent_sleep_hours=[5.0, 5.5, 4.8])
    sleep_msgs = [s for s in suggestions if s['category'] == 'sleep']
    assert sleep_msgs
    assert 'below' in sleep_msgs[0]['message'].lower()


def test_calories_over_target_by_more_than_200_triggers_moderation_advice():
    suggestions = generate_suggestions(calories_consumed=2500, calorie_target=2000)
    nutrition_msgs = [s for s in suggestions if s['category'] == 'nutrition']
    assert any('moderat' in s['message'].lower() for s in nutrition_msgs)


def test_diabetes_condition_avoids_high_glycaemic_recommendation_language():
    suggestions = generate_suggestions(health_conditions='diabetes,hypertension')
    nutrition_msgs = [s for s in suggestions if s['category'] == 'nutrition']
    assert any('diabetes' in s['message'].lower() for s in nutrition_msgs)
    # General wellness guidance only — never phrased as diagnosis/treatment.
    for s in nutrition_msgs:
        assert 'diagnos' not in s['message'].lower()
        assert 'treatment' not in s['message'].lower()


def test_suggestions_capped_between_four_and_six():
    suggestions = generate_suggestions(
        water_ml=100,
        water_target_ml=2500,
        recent_sleep_hours=[4, 4, 4],
        todays_exercise_minutes=0,
        calories_consumed=3000,
        calorie_target=2000,
        health_conditions='diabetes',
        goal='lose_weight',
        bmi=28,
    )
    assert 4 <= len(suggestions) <= 6


def test_two_users_with_different_data_get_different_suggestions():
    """Explicit check that suggestions are not identical for every user."""
    user_a = generate_suggestions(water_ml=2500, water_target_ml=2500, todays_exercise_minutes=45)
    user_b = generate_suggestions(water_ml=200, water_target_ml=2500, todays_exercise_minutes=0)
    assert user_a != user_b
