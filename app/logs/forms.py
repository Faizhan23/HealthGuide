from flask_wtf import FlaskForm
from wtforms import FloatField, IntegerField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, ValidationError


class MealLogForm(FlaskForm):
    meal_type = SelectField(
        'Meal',
        choices=[
            ('breakfast', 'Breakfast'),
            ('lunch', 'Lunch'),
            ('dinner', 'Dinner'),
            ('snack', 'Snack'),
        ],
        validators=[DataRequired()],
    )
    food_name = StringField('Food', validators=[DataRequired(), Length(min=1, max=150)])
    portion = StringField('Portion', validators=[DataRequired(), Length(min=1, max=100)])
    calories = IntegerField(
        'Calories', validators=[DataRequired(), NumberRange(min=0, max=10000, message='Enter a realistic calorie value.')]
    )
    submit = SubmitField('Log Meal')


class WaterLogForm(FlaskForm):
    amount_ml = IntegerField(
        'Amount (ml)',
        validators=[DataRequired(), NumberRange(min=1, max=5000, message='Enter between 1 and 5000 ml.')],
    )
    submit = SubmitField('Log Water')


class ExerciseLogForm(FlaskForm):
    exercise_type = SelectField(
        'Exercise Type',
        choices=[
            ('walking', 'Walking'),
            ('running', 'Running'),
            ('cycling', 'Cycling'),
            ('swimming', 'Swimming'),
            ('weight_training', 'Weight Training'),
            ('yoga', 'Yoga'),
            ('hiit', 'HIIT'),
            ('sports', 'Sports'),
            ('dancing', 'Dancing'),
            ('other', 'Other'),
        ],
        validators=[DataRequired()],
    )
    duration_minutes = IntegerField(
        'Duration (minutes)',
        validators=[DataRequired(), NumberRange(min=1, max=600, message='Enter between 1 and 600 minutes.')],
    )
    submit = SubmitField('Log Exercise')


class SleepLogForm(FlaskForm):
    hours_slept = FloatField(
        'Hours Slept',
        validators=[DataRequired(), NumberRange(min=0, max=24, message='Enter between 0 and 24 hours.')],
    )
    submit = SubmitField('Log Sleep')


class WeightLogForm(FlaskForm):
    weight_kg = FloatField(
        'Weight (kg)',
        validators=[DataRequired(), NumberRange(min=20, max=400, message='Enter a realistic weight in kg.')],
    )
    submit = SubmitField('Log Weight')

    def validate_weight_kg(self, field):
        if field.data is not None and field.data <= 0:
            raise ValidationError('Weight must be a positive number.')
