from app.profile.utils import (
    calculate_bmi,
    calculate_bmr,
    calculate_daily_calorie_target,
    classify_bmi,
)


def test_calculate_bmi():
    # 70kg at 175cm -> 70 / 1.75^2 = 22.857...
    assert calculate_bmi(70, 175) == 22.9


def test_classify_bmi_boundaries():
    assert classify_bmi(18.4) == 'Underweight'
    assert classify_bmi(24.9) == 'Normal weight'
    assert classify_bmi(29.9) == 'Overweight'
    assert classify_bmi(30.0) == 'Obese'


def test_calculate_bmr_male():
    bmr = calculate_bmr(weight_kg=70, height_cm=175, age=30, gender='male')
    expected = 66.5 + (13.75 * 70) + (5.003 * 175) - (6.755 * 30)
    assert bmr == round(expected, 1)


def test_calculate_bmr_female():
    bmr = calculate_bmr(weight_kg=60, height_cm=165, age=25, gender='female')
    expected = 655.1 + (9.563 * 60) + (1.850 * 165) - (4.676 * 25)
    assert bmr == round(expected, 1)


def test_calorie_target_applies_deficit_for_weight_loss():
    bmr = 1500
    sedentary_maintenance = calculate_daily_calorie_target(bmr, 'sedentary', 'maintain_weight')
    sedentary_deficit = calculate_daily_calorie_target(bmr, 'sedentary', 'lose_weight')
    assert sedentary_deficit == sedentary_maintenance - 500


def test_calorie_target_never_drops_below_safety_floor():
    # A very low BMR with a large deficit should still hit the 1200 kcal floor.
    target = calculate_daily_calorie_target(bmr=800, activity_level='sedentary', goal='lose_weight')
    assert target == 1200
