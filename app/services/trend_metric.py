
from datetime import timedelta

from sklearn.linear_model import LinearRegression

MINIMUM_RECORDS = 5
FORECAST_WEEKS = 4


def forecast_weight(weight_logs):
   
    if len(weight_logs) < MINIMUM_RECORDS:
        return None

    sorted_logs = sorted(weight_logs, key=lambda pair: pair[0])
    first_date = sorted_logs[0][0]

    X = [[(dt - first_date).days] for dt, _ in sorted_logs]
    y = [weight for _, weight in sorted_logs]

    model = LinearRegression()
    model.fit(X, y)

    last_date = sorted_logs[-1][0]
    last_day_offset = (last_date - first_date).days

    forecast_points = []
    for week in range(1, FORECAST_WEEKS + 1):
        future_offset = last_day_offset + (week * 7)
        predicted_weight = round(float(model.predict([[future_offset]])[0]), 1)
        future_date = first_date + timedelta(days=future_offset)
        forecast_points.append({'date': future_date, 'predicted_weight_kg': predicted_weight})

    return {
        'historical': [{'date': dt, 'weight_kg': w} for dt, w in sorted_logs],
        'forecast': forecast_points,
        'slope_kg_per_week': round(float(model.coef_[0]) * 7, 3),
    }
