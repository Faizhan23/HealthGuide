
CATEGORIES = ('hydration', 'exercise', 'sleep', 'nutrition')


def _hydration_rule(water_ml, water_target_ml):
    if not water_target_ml or water_target_ml <= 0:
        return None
    pct = water_ml / water_target_ml
    if pct < 0.5:
        return {
            'category': 'hydration',
            'message': (
                f"You've had {water_ml} ml of your {water_target_ml} ml target so far — "
                "try to catch up with a glass of water now."
            ),
        }
    if pct >= 1.0:
        return {
            'category': 'hydration',
            'message': f"Nice — you've hit your {water_target_ml} ml hydration target today.",
        }
    return None


def _sleep_rule(recent_sleep_hours):
    if not recent_sleep_hours:
        return None
    window = recent_sleep_hours[:3]
    avg = sum(window) / len(window)
    if avg < 6:
        return {
            'category': 'sleep',
            'message': (
                f"Your recent average is {avg:.1f} hrs/night, below the recommended range. "
                "Try a consistent bedtime and limiting screens beforehand."
            ),
        }
    return {
        'category': 'sleep',
        'message': f"Your recent average of {avg:.1f} hrs/night is in a healthy range — keep it up.",
    }


def _exercise_rule(todays_exercise_minutes):
    if todays_exercise_minutes is None or todays_exercise_minutes == 0:
        return {
            'category': 'exercise',
            'message': "No activity logged yet today — even a 15-20 minute walk counts.",
        }
    if todays_exercise_minutes < 30:
        return {
            'category': 'exercise',
            'message': f"You've logged {todays_exercise_minutes} min today — a bit more would reach the general 30 min/day activity guideline.",
        }
    return {
        'category': 'exercise',
        'message': f"Great work — {todays_exercise_minutes} min of activity logged today.",
    }


def _nutrition_calorie_rule(calories_consumed, calorie_target):
    if calorie_target is None or calorie_target <= 0 or calories_consumed is None:
        return None
    over_by = calories_consumed - calorie_target
    if over_by > 200:
        return {
            'category': 'nutrition',
            'message': (
                f"You're about {round(over_by)} kcal over your {round(calorie_target)} kcal target today — "
                "consider moderating portions for the rest of the day."
            ),
        }
    return None


def _nutrition_condition_rule(health_conditions):
    if health_conditions and 'diabetes' in health_conditions:
        return {
            'category': 'nutrition',
            'message': (
                "Since you've noted diabetes on your profile, favor lower-glycaemic foods "
                "(whole grains, vegetables, legumes) over refined sugars and white starches today."
            ),
        }
    return None


def _goal_bmi_rule(goal, bmi):
    if goal == 'lose_weight' and bmi is not None and bmi > 25:
        return {
            'category': 'nutrition',
            'message': (
                "With a lose-weight goal and a BMI above 25, aim for aerobic exercise "
                "at least 4 times a week alongside your calorie target."
            ),
        }
    return None


def generate_suggestions(
    water_ml=None,
    water_target_ml=None,
    recent_sleep_hours=None,
    todays_exercise_minutes=None,
    calories_consumed=None,
    calorie_target=None,
    health_conditions=None,
    goal=None,
    bmi=None,
    max_suggestions=6,
):
   
    candidates = [
        _hydration_rule(water_ml, water_target_ml),
        _sleep_rule(recent_sleep_hours),
        _exercise_rule(todays_exercise_minutes),
        _nutrition_calorie_rule(calories_consumed, calorie_target),
        _nutrition_condition_rule(health_conditions),
        _goal_bmi_rule(goal, bmi),
    ]
    suggestions = [c for c in candidates if c is not None]
    return suggestions[:max_suggestions]
