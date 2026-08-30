import pickle
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

ARTIFACT_DIR = Path(__file__).parent / 'model_artifacts'
ARTIFACT_PATH = ARTIFACT_DIR / 'healthlogic_model.pkl'

FEATURES = ['Gender', 'Age', 'Height', 'Weight', 'FAF']
TARGET = 'NObeyesdad'

ACTIVITY_TO_FAF = {
    'sedentary': 0.0,
    'lightly_active': 1.0,
    'moderately_active': 2.0,
    'very_active': 3.0,
}

def train(dataset_csv_path):
    df = pd.read_csv(dataset_csv_path)

    missing = [c for c in FEATURES + [TARGET] if c not in df.columns]
    if missing:
        raise ValueError(f'Dataset is missing expected columns: {missing}')

    data = df[FEATURES + [TARGET]].copy()

    gender_encoder = LabelEncoder()
    data['Gender'] = gender_encoder.fit_transform(data['Gender'])

    target_encoder = LabelEncoder()
    data['target_enc'] = target_encoder.fit_transform(data[TARGET])

    X = data[FEATURES]
    y = data['target_enc']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, target_names=target_encoder.classes_)

    print(f'Test accuracy: {accuracy:.4f}')
    print(report)

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    artifacts = {
        'model': clf,
        'gender_encoder': gender_encoder,
        'target_encoder': target_encoder,
        'feature_order': FEATURES,
        'activity_to_faf': ACTIVITY_TO_FAF,
        'test_accuracy': float(accuracy),
        'n_train_samples': len(X_train),
        'n_test_samples': len(X_test),
        'trained_on': f'{dataset_csv_path} (Kaggle Obesity Risk dataset)',
    }
    with open(ARTIFACT_PATH, 'wb') as f:
        pickle.dump(artifacts, f)

    print(f'Saved model to {ARTIFACT_PATH}')
    return artifacts


if __name__ == '__main__':
    import sys

    csv_path = sys.argv[1] if len(sys.argv) > 1 else 'ObesityDataSet.csv'
    train(csv_path)
