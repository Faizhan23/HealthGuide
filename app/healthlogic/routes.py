from flask import Blueprint, render_template
from flask_login import current_user, login_required

from app.healthlogic.predict import get_model_metadata, is_model_available, predict_risk

healthlogic_bp = Blueprint('healthlogic', __name__, url_prefix='/healthlogic')


@healthlogic_bp.route('/')
@login_required
def index():
    """HealthLogic risk classifier page (Stage 13). current_user's own
    profile data only; never crashes if the model or profile is missing."""
    profile = current_user.health_profile

    if profile is None:
        return render_template('healthlogic/index.html', profile=None, prediction=None, model_available=False)

    if not is_model_available():
        return render_template(
            'healthlogic/index.html', profile=profile, prediction=None, model_available=False
        )

    prediction = predict_risk(
        gender=profile.gender,
        age=profile.age,
        height_cm=profile.height_cm,
        weight_kg=profile.weight_kg,
        activity_level=profile.activity_level,
    )

    return render_template(
        'healthlogic/index.html',
        profile=profile,
        prediction=prediction,
        model_available=True,
        model_metadata=get_model_metadata(),
    )
