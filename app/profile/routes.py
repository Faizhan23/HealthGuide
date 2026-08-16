from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models.health_profile import HealthProfile
from app.profile.forms import HealthProfileForm
from app.profile.utils import build_derived_metrics

profile_bp = Blueprint('profile', __name__, url_prefix='/profile')


def _apply_form_to_profile(form, profile):
    """Copy validated form data onto a HealthProfile instance and recompute
    every derived metric (BMI, BMR, calorie target, water target)."""
    profile.age = form.age.data
    profile.gender = form.gender.data
    profile.height_cm = form.height_cm.data
    profile.weight_kg = form.weight_kg.data
    profile.activity_level = form.activity_level.data
    profile.health_conditions = ','.join(form.health_conditions.data) or 'none'
    profile.goal = form.goal.data
    profile.sleep_hours = form.sleep_hours.data

    metrics = build_derived_metrics(
        weight_kg=profile.weight_kg,
        height_cm=profile.height_cm,
        age=profile.age,
        gender=profile.gender,
        activity_level=profile.activity_level,
        goal=profile.goal,
    )
    for key, value in metrics.items():
        setattr(profile, key, value)


@profile_bp.route('/setup', methods=['GET', 'POST'])
@login_required
def setup():
    """One-time health profile creation, shown right after first login."""
    if current_user.health_profile is not None:
        return redirect(url_for('profile.view'))

    form = HealthProfileForm()
    if form.validate_on_submit():
        profile = HealthProfile(user_id=current_user.id)
        _apply_form_to_profile(form, profile)
        db.session.add(profile)
        db.session.commit()

        flash('Your health profile has been created.', 'success')
        return redirect(url_for('profile.view'))

    return render_template('profile/setup.html', form=form, editing=False)


@profile_bp.route('/edit', methods=['GET', 'POST'])
@login_required
def edit():
    """Edit an existing profile; every derived metric is recalculated on save."""
    profile = current_user.health_profile
    if profile is None:
        return redirect(url_for('profile.setup'))

    form = HealthProfileForm(obj=profile)

    if form.validate_on_submit():
        _apply_form_to_profile(form, profile)
        db.session.commit()
        flash('Your health profile has been updated.', 'success')
        return redirect(url_for('profile.view'))

    if not form.is_submitted():
        # Pre-populate the checkbox field; FlaskForm(obj=...) doesn't know
        # how to split the stored comma-separated string on its own.
        form.health_conditions.data = profile.health_conditions_list

    return render_template('profile/setup.html', form=form, editing=True)


@profile_bp.route('/')
@login_required
def view():
    """Read-only summary of the profile and its calculated targets."""
    profile = current_user.health_profile
    if profile is None:
        return redirect(url_for('profile.setup'))
    return render_template('profile/view.html', profile=profile)
