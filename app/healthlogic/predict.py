
import pickle
from pathlib import Path

ARTIFACT_PATH = Path(__file__).parent / 'model_artifacts' / 'healthlogic_model.pkl'

_artifacts = None
_load_error = None


def _load_artifacts():
    global _artifacts, _load_error
    if _artifacts is not None or _load_error is not None:
        return
    try:
        with open(ARTIFACT_PATH, 'rb') as f:
            _artifacts = pickle.load(f)
    except FileNotFoundError as exc:
        _load_error = str(exc)


def is_model_available():
    _load_artifacts()
    return _artifacts is not None


def predict_risk(gender, age, height_cm, weight_kg, activity_level):
   
    _load_artifacts()
    if _artifacts is None:
        return None

    model = _artifacts['model']
    gender_encoder = _artifacts['gender_encoder']
    target_encoder = _artifacts['target_encoder']
    activity_to_faf = _artifacts['activity_to_faf']

    gender_map = {'male': 'Male', 'female': 'Female'}
    dataset_gender = gender_map.get(gender)
    if dataset_gender is None or dataset_gender not in gender_encoder.classes_:
        return None

    faf = activity_to_faf.get(activity_level)
    if faf is None:
        return None

    height_m = height_cm / 100

    gender_enc = gender_encoder.transform([dataset_gender])[0]
    feature_order = _artifacts['feature_order']
    row = {'Gender': gender_enc, 'Age': age, 'Height': height_m, 'Weight': weight_kg, 'FAF': faf}
    import pandas as pd
    feature_vector = pd.DataFrame([[row[col] for col in feature_order]], columns=feature_order)

    prediction = model.predict(feature_vector)[0]
    probabilities = model.predict_proba(feature_vector)[0]
    confidence = round(float(max(probabilities)) * 100, 1)

    risk_category = target_encoder.inverse_transform([prediction])[0]

    return {
        'risk_category': risk_category.replace('_', ' '),
        'confidence_percent': confidence,
    }


def get_model_metadata():
    _load_artifacts()
    if _artifacts is None:
        return None
    return {
        'test_accuracy': _artifacts['test_accuracy'],
        'n_train_samples': _artifacts['n_train_samples'],
        'n_test_samples': _artifacts['n_test_samples'],
        'trained_on': _artifacts['trained_on'],
        'categories': list(_artifacts['target_encoder'].classes_),
    }
