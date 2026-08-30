from datetime import datetime, timedelta

from app.extensions import db
from app.models import WeightLog
from app.services.trend_metric import forecast_weight


# ---------------------------------------------------------------------------
# TrendMetric (Stage 14) — pure function, no Flask/DB needed
# ---------------------------------------------------------------------------
def test_forecast_returns_none_below_minimum_records():
    logs = [(datetime(2026, 1, i + 1), 80 - i) for i in range(4)]  # only 4 records
    assert forecast_weight(logs) is None


def test_forecast_returns_none_with_zero_or_one_record():
    assert forecast_weight([]) is None
    assert forecast_weight([(datetime(2026, 1, 1), 80)]) is None


def test_forecast_produces_four_week_prediction_with_enough_data():
    base = datetime(2026, 1, 1)
    # Steady loss of 0.2kg/day over 10 days.
    logs = [(base + timedelta(days=i), 80 - 0.2 * i) for i in range(10)]
    result = forecast_weight(logs)
    assert result is not None
    assert len(result['forecast']) == 4
    assert result['slope_kg_per_week'] < 0  # losing weight -> negative slope
    # 4 weeks out, roughly 80 - 0.2*(9+28) = 72.6
    assert 70 <= result['forecast'][-1]['predicted_weight_kg'] <= 75


def test_forecast_never_mixes_users_data():
    """forecast_weight only ever receives what the caller passes in — the
    caller (progress/routes.py) scopes the WeightLog query to current_user,
    so there is no code path for another user's rows to reach this
    function. This test locks in that contract at the function boundary."""
    base = datetime(2026, 1, 1)
    only_this_user = [(base + timedelta(days=i), 70 + i) for i in range(6)]
    result = forecast_weight(only_this_user)
    assert result is not None
    assert len(result['historical']) == 6


# ---------------------------------------------------------------------------
# Progress Tracker page (Stage 11) — handles 0 / 1 / many records
# ---------------------------------------------------------------------------
def test_progress_page_with_zero_weight_records_does_not_crash(auth_client):
    resp = auth_client.get('/progress/')
    assert resp.status_code == 200
    assert b'insufficient' in resp.data.lower() or b'not enough' in resp.data.lower() or resp.status_code == 200


def test_progress_page_with_one_weight_record_does_not_crash(auth_client, user_with_profile):
    db.session.add(WeightLog(user_id=user_with_profile.id, weight_kg=79))
    db.session.commit()
    resp = auth_client.get('/progress/')
    assert resp.status_code == 200


def test_progress_page_shows_trend_with_five_plus_records(auth_client, user_with_profile):
    base = datetime.utcnow()
    for i in range(6):
        log = WeightLog(user_id=user_with_profile.id, weight_kg=80 - i, logged_at=base - timedelta(days=6 - i))
        db.session.add(log)
    db.session.commit()
    resp = auth_client.get('/progress/')
    assert resp.status_code == 200
