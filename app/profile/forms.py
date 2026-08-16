from flask_wtf import FlaskForm
from wtforms import FloatField, IntegerField, SelectField, SelectMultipleField, SubmitField
from wtforms.validators import DataRequired, NumberRange
from wtforms.widgets import CheckboxInput, ListWidget


class MultiCheckboxField(SelectMultipleField):
    """Renders a SelectMultipleField as a list of checkboxes instead of a
    <select multiple>, used for the health conditions field."""

    widget = ListWidget(prefix_label=False)
    option_widget = CheckboxInput()


class HealthProfileForm(FlaskForm):
    age = IntegerField('Age', validators=[DataRequired(), NumberRange(min=13, max=110)])

    gender = SelectField(
        'Gender',
        choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')],
        validators=[DataRequired()],
    )

    height_cm = FloatField(
        'Height (cm)', validators=[DataRequired(), NumberRange(min=100, max=250)]
    )
    weight_kg = FloatField(
        'Weight (kg)', validators=[DataRequired(), NumberRange(min=30, max=300)]
    )

    activity_level = SelectField(
        'Activity Level',
        choices=[
            ('sedentary', 'Sedentary (little or no exercise)'),
            ('lightly_active', 'Lightly Active (1-3 days/week)'),
            ('moderately_active', 'Moderately Active (3-5 days/week)'),
            ('very_active', 'Very Active (6-7 days/week)'),
        ],
        validators=[DataRequired()],
    )

    health_conditions = MultiCheckboxField(
        'Health Conditions (select any that apply)',
        choices=[
            ('none', 'None'),
            ('diabetes', 'Diabetes'),
            ('hypertension', 'Hypertension'),
            ('other', 'Other'),
        ],
    )

    goal = SelectField(
        'Wellness Goal',
        choices=[
            ('lose_weight', 'Lose Weight'),
            ('maintain_weight', 'Maintain Weight'),
            ('gain_muscle', 'Gain Muscle'),
        ],
        validators=[DataRequired()],
    )

    sleep_hours = FloatField(
        'Average Sleep (hours/night)', validators=[DataRequired(), NumberRange(min=0, max=24)]
    )

    submit = SubmitField('Save Profile')
