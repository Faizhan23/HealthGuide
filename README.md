# HealthGuide - Backend Starter (Auth + Health Profile)

A Flask application-factory backend implementing:

- User registration/login (Flask-Login session handling, bcrypt hashing, moderate password policy)
- One-time Health Profile Setup capturing age, gender, height, weight, activity level, health
  conditions, wellness goal, and sleep
- BMI + BMI category, BMR (Harris-Benedict equation), daily calorie target, and daily water
  target, recalculated on every profile save
- MySQL via SQLAlchemy (PyMySQL driver), with Flask-Migrate wired in for schema changes

This covers modules 1-2 of the wider HealthGuide proposal (auth + profile). The logging modules,
dashboard, rule engine, HealthLogic, and TrendMetric described in the proposal are not built here
but the structure (blueprints, models, templates) is set up to extend into them.

## Directory structure

```
healthguide/
├── app/
│   ├── __init__.py            # Application factory (create_app)
│   ├── config.py              # Dev/Testing/Production config, builds MySQL URI from .env
│   ├── extensions.py          # db, login_manager, bcrypt, migrate, csrf instances
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py            # User model (auth identity)
│   │   └── health_profile.py  # HealthProfile model (1:1 with User)
│   ├── auth/                  # Blueprint: registration, login, logout
│   │   ├── forms.py
│   │   └── routes.py
│   ├── profile/                # Blueprint: profile setup/edit/view
│   │   ├── forms.py
│   │   ├── utils.py            # BMI / Harris-Benedict BMR / calorie & water target calculations
│   │   └── routes.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── auth/{login,register}.html
│   │   └── profile/{setup,view}.html
│   └── static/{css/style.css, js/main.js}
├── tests/
│   ├── conftest.py
│   └── test_health_calculations.py
├── requirements.txt
├── .env.example
├── run.py
└── README.md
```

## 1. Prerequisites

- Python 3.10+
- MySQL Server 8.x running locally (or reachable), plus MySQL Workbench for schema
  inspection/administration if you'd like a GUI

## 2. Set up the Python environment

```bash
cd healthguide
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Create the MySQL database

Using MySQL Workbench, or the `mysql` CLI:

```sql
CREATE DATABASE healthguide_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- Optional: a dedicated app user instead of using root
CREATE USER 'healthguide_app'@'localhost' IDENTIFIED BY 'a-strong-password';
GRANT ALL PRIVILEGES ON healthguide_db.* TO 'healthguide_app'@'localhost';
FLUSH PRIVILEGES;
```

## 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in:

- `SECRET_KEY` — generate one with `python -c "import secrets; print(secrets.token_hex(32))"`
- `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DB` — matching what you
  created in step 3

## 5. Initialize the database tables

You have two options — pick one.

**Option A — quick local setup (no migration history):**

```bash
flask init-db
```

This calls `db.create_all()` directly from the models. Good for first getting things running.

**Option B — Flask-Migrate (recommended once the schema will change over time):**

```bash
flask db init          # only once, creates the migrations/ folder
flask db migrate -m "Initial migration: users and health_profiles"
flask db upgrade
```

Use Option B going forward any time you change a model, so schema history stays tracked instead
of being silently altered.

## 6. Run the app

```bash
flask run
# or: python run.py
```

Visit `http://127.0.0.1:5000/auth/register` to create an account. First-time users are routed to
the Health Profile Setup page after login; returning users with a saved profile land on their
profile view showing BMI, BMR, calorie target, and water target.

## 7. Run the tests

```bash
pytest
```

`tests/test_health_calculations.py` unit-tests the BMI/BMR/calorie functions directly (no
database needed). `tests/conftest.py` also wires up an app fixture against a separate
`healthguide_test_db` (see `TestingConfig` in `app/config.py`) for future route-level tests.

## Notes on the calculations (`app/profile/utils.py`)

- **BMI**: `weight_kg / (height_m ** 2)`, classified into WHO bands (Underweight / Normal weight
  / Overweight / Obese).
- **BMR**: original 1918 Harris-Benedict equation, as cited in the project proposal's references.
  Male and female coefficient sets are both implemented; a user who selects "Other" for gender
  gets the average of both, since Harris-Benedict doesn't define a third set.
- **Daily calorie target**: BMR × activity multiplier (1.2 / 1.375 / 1.55 / 1.725) = TDEE, then
  ±kcal by goal (-500 for Lose Weight, 0 for Maintain, +350 for Gain Muscle), floored at 1200
  kcal/day as a basic safety guard.
- **Water target**: ~35 ml per kg of body weight, a commonly used general hydration guideline.

None of this is medical advice — every profile page carries a disclaimer, matching the ethical
feasibility section of the proposal.
