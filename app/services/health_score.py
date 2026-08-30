
COMPONENT_WEIGHT = 20  

def _bmi_component(bmi_category):
    if bmi_category is None:
        return None
    mapping = {
        'Normal weight': 1.0,
        'Overweight': 0.6,
        'Underweight': 0.6,
        'Obese': 0.3,
    }
    return mapping.get(bmi_category, 0.5)


def _calorie_component(calories_consumed, calorie_target):
    if calorie_target is None or calorie_target <= 0 or calories_consumed is None:
        return None
    deviation = abs(calories_consumed - calorie_target) / calorie_target
    if deviation <= 0.10:
        return 1.0
    if deviation <= 0.25:
        return 0.7
    if deviation <= 0.50:
        return 0.4
    return 0.1


def _hydration_component(water_ml, water_target_ml):
    if water_target_ml is None or water_target_ml <= 0:
        return None
    return min(water_ml / water_target_ml, 1.0)


def _sleep_component(sleep_quality):
    if sleep_quality is None:
        return None
    mapping = {'Excellent': 1.0, 'Good': 1.0, 'Fair': 0.6, 'Poor': 0.2}
    return mapping.get(sleep_quality, 0.5)


def _exercise_component(exercise_minutes):
    if exercise_minutes is None:
        return None
    return min(exercise_minutes / 30, 1.0)


def calculate_health_score(
    bmi_category=None,
    calories_consumed=None,
    calorie_target=None,
    water_ml=None,
    water_target_ml=None,
    sleep_quality=None,
    exercise_minutes=None,
):
    
    components = {
        'bmi': _bmi_component(bmi_category),
        'calories': _calorie_component(calories_consumed, calorie_target),
        'hydration': _hydration_component(water_ml, water_target_ml),
        'sleep': _sleep_component(sleep_quality),
        'exercise': _exercise_component(exercise_minutes),
    }

    available = {k: v for k, v in components.items() if v is not None}
    if not available:
        return None, components

    raw_score = (sum(available.values()) / len(available)) * 100
    score = int(round(max(0, min(raw_score, 100))))
    return score, components
