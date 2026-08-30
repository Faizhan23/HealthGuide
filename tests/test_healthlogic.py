"""
HealthLogic (Stage 13) tests.

The trained model artifact ships in the repo at
app/healthlogic/model_artifacts/healthlogic_model.pkl (produced by
train_model.py against the real Kaggle Obesity dataset — see that file's
docstring for the two honestly-documented deviations from the original
proposal: 7 real dataset categories instead of 6, and a 5-feature set
limited to what HealthProfile actually collects).
"""
from app.healthlogic.predict import is_model_available, predict_risk


def test_model_artifact_is_available():
    assert is_model_available() is True


def test_predict_risk_returns_category_and_confidence():
    result = predict_risk(
        gender='male', age=30, height_cm=175, weight_kg=80, activity_level='sedentary'
    )
    assert result is not None
    assert 'risk_category' in result
    assert 0 <= result['confidence_percent'] <= 100


def test_predict_risk_handles_gender_other_gracefully():
    """'other' has no equivalent in the training data (Male/Female only) —
    predict_risk must fail closed (return None), never guess."""
    result = predict_risk(
        gender='other', age=30, height_cm=175, weight_kg=80, activity_level='sedentary'
    )
    assert result is None


def test_predict_risk_handles_unmapped_activity_level():
    result = predict_risk(
        gender='male', age=30, height_cm=175, weight_kg=80, activity_level='not_a_real_level'
    )
    assert result is None


def test_healthlogic_page_requires_completed_profile(auth_client, user_with_profile):
    resp = auth_client.get('/healthlogic/')
    assert resp.status_code == 200


def test_healthlogic_page_does_not_crash_without_profile(app, client):
    from app.models import User

    user = User(name='No Profile', email='noprofile@example.com')
    user.set_password('Password123')
    with app.app_context():
        from app.extensions import db

        db.session.add(user)
        db.session.commit()

    from tests.conftest import login

    login(client, email='noprofile@example.com')
    resp = client.get('/healthlogic/', follow_redirects=True)
    assert resp.status_code == 200
