
ACTIVITY_MULTIPLIERS = {
    'sedentary': 1.20,
    'lightly_active': 1.375,
    'moderately_active': 1.55,
    'very_active': 1.725,
}

GOAL_ADJUSTMENTS = {
    'lose_weight': -500,     
    'maintain_weight': 0,
    'gain_muscle': 350,    
}

BMI_CATEGORIES = (
    (18.5, 'Underweight'),
    (25.0, 'Normal weight'),
    (30.0, 'Overweight'),
    (float('inf'), 'Obese'),
)

WATER_ML_PER_KG = 35  
MINIMUM_SAFE_CALORIE_FLOOR = 1200  


def calculate_bmi(weight_kg, height_cm):
    """BMI = weight(kg) / height(m)^2, rounded to 1 decimal place."""
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)


def classify_bmi(bmi):
    """Map a BMI value to its WHO weight-status category."""
    for upper_bound, label in BMI_CATEGORIES:
        if bmi < upper_bound:
            return label
    return 'Obese'


def calculate_bmr(weight_kg, height_cm, age, gender):

    male_bmr = 66.5 + (13.75 * weight_kg) + (5.003 * height_cm) - (6.755 * age)
    female_bmr = 655.1 + (9.563 * weight_kg) + (1.850 * height_cm) - (4.676 * age)

    if gender == 'male':
        return round(male_bmr, 1)
    if gender == 'female':
        return round(female_bmr, 1)
    return round((male_bmr + female_bmr) / 2, 1)


def calculate_daily_calorie_target(bmr, activity_level, goal):
   
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.20)
    tdee = bmr * multiplier
    target = tdee + GOAL_ADJUSTMENTS.get(goal, 0)
    return round(max(target, MINIMUM_SAFE_CALORIE_FLOOR), 1)


def calculate_water_target_ml(weight_kg):
    """A simple, commonly cited hydration guideline of ~35 ml per kg of body weight."""
    return int(round(weight_kg * WATER_ML_PER_KG))


def build_derived_metrics(weight_kg, height_cm, age, gender, activity_level, goal):
  
    bmi = calculate_bmi(weight_kg, height_cm)
    bmr = calculate_bmr(weight_kg, height_cm, age, gender)
    return {
        'bmi': bmi,
        'bmi_category': classify_bmi(bmi),
        'bmr': bmr,
        'daily_calorie_target': calculate_daily_calorie_target(bmr, activity_level, goal),
        'daily_water_target_ml': calculate_water_target_ml(weight_kg),
    }
