"""
Exercise calorie-burn estimation (Stage 4 — Exercise Logger).

Uses the standard MET (Metabolic Equivalent of Task) formula, which is the
same transparent, published approach used by most fitness trackers and
requires no external API:

    calories_burned = MET x weight_kg x (duration_minutes / 60)

MET values below are widely published averages (Compendium of Physical
Activities). This is a general wellness estimate, not a clinical measurement.
"""

# exercise_type slug -> MET value
MET_VALUES = {
    'walking': 3.5,
    'running': 9.8,
    'cycling': 7.5,
    'swimming': 8.0,
    'weight_training': 5.0,
    'yoga': 2.5,
    'hiit': 8.0,
    'sports': 7.0,
    'dancing': 4.5,
    'other': 4.0,
}

EXERCISE_TYPE_LABELS = {
    'walking': 'Walking',
    'running': 'Running',
    'cycling': 'Cycling',
    'swimming': 'Swimming',
    'weight_training': 'Weight Training',
    'yoga': 'Yoga',
    'hiit': 'HIIT',
    'sports': 'Sports',
    'dancing': 'Dancing',
    'other': 'Other',
}


def calculate_calories_burned(exercise_type, duration_minutes, weight_kg):
    """Estimate calories burned for one session.

    Falls back to the 'other' MET value for an unrecognized exercise_type
    rather than raising, since the type is chosen from a fixed select field
    and this keeps the calculation defensive.
    """
    met = MET_VALUES.get(exercise_type, MET_VALUES['other'])
    hours = duration_minutes / 60
    calories = met * weight_kg * hours
    return round(calories, 1)
