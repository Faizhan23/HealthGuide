-- ============================================================================
-- HealthGuide MySQL schema
--
-- This replaces the earlier draft SQL. Two corrections vs. that draft:
--
-- 1) DATABASE NAME: the app now consistently uses `healthguide` (not
--    `healthguide_db`) in app/config.py, .env.example and README.md.
--
-- 2) COLUMN NAMES / ENUM VALUES: the draft SQL used `wellness_goal` and
--    `avg_sleep_hours`, and a gender/goal enum that didn't match the actual
--    Flask-WTF forms. The existing application code (app/models/health_profile.py,
--    app/profile/forms.py) already works and is the source of truth, so this
--    schema was regenerated to match it exactly:
--      - column is `goal`, not `wellness_goal`
--      - column is `sleep_hours`, not `avg_sleep_hours`
--      - gender allows 'male' | 'female' | 'other' (form has an "Other" option)
--      - activity_level values are 'sedentary' | 'lightly_active' |
--        'moderately_active' | 'very_active' (form choices), not the draft's
--        'light'/'moderate'/'active'/'very_active'
--      - goal values are 'lose_weight' | 'maintain_weight' | 'gain_muscle'
--        (form choices), not the draft's 'gain_weight'/'improve_fitness'
--    These are stored as VARCHAR (matching db.Column(db.String(...)) in the
--    models) rather than ENUM, so the application and schema can never drift
--    out of sync the way the draft did — Flask-Migrate manages this from the
--    models going forward; this file is for a manual/fresh MySQL setup only.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS healthguide
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE healthguide;

-- ----------------------------------------------------------------------------
-- users
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  name          VARCHAR(100) NOT NULL,
  email         VARCHAR(120) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- health_profiles  (matches app/models/health_profile.py exactly)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS health_profiles (
  id                     INT AUTO_INCREMENT PRIMARY KEY,
  user_id                INT NOT NULL,
  age                    INT NOT NULL,
  gender                 VARCHAR(10) NOT NULL,
  height_cm              DOUBLE NOT NULL,
  weight_kg              DOUBLE NOT NULL,
  activity_level         VARCHAR(20) NOT NULL,
  health_conditions      VARCHAR(255) NULL DEFAULT 'none',
  goal                   VARCHAR(20) NOT NULL,
  sleep_hours            DOUBLE NOT NULL,
  bmi                    DOUBLE NULL,
  bmi_category            VARCHAR(30) NULL,
  bmr                    DOUBLE NULL,
  daily_calorie_target   DOUBLE NULL,
  daily_water_target_ml  INT NULL,
  created_at             DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at             DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_health_profiles_user_id (user_id),
  CONSTRAINT fk_health_profiles_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT ck_health_profile_age_range CHECK (age > 0 AND age < 150),
  CONSTRAINT ck_health_profile_height_positive CHECK (height_cm > 0),
  CONSTRAINT ck_health_profile_weight_positive CHECK (weight_kg > 0),
  CONSTRAINT ck_health_profile_sleep_range CHECK (sleep_hours >= 0 AND sleep_hours <= 24)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- meal_logs  (Stage 2 — Meal Logger)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS meal_logs (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  user_id    INT NOT NULL,
  meal_type  VARCHAR(20) NOT NULL,
  food_name  VARCHAR(150) NOT NULL,
  portion    VARCHAR(100) NOT NULL,
  calories   INT NOT NULL,
  logged_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_meal_logs_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT ck_meal_logs_calories_nonneg CHECK (calories >= 0),
  KEY ix_meal_logs_user_logged_at (user_id, logged_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- water_logs  (Stage 3 — Water Logger)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS water_logs (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  user_id    INT NOT NULL,
  amount_ml  INT NOT NULL,
  logged_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_water_logs_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT ck_water_logs_amount_positive CHECK (amount_ml > 0),
  KEY ix_water_logs_user_logged_at (user_id, logged_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- exercise_logs  (Stage 4 — Exercise Logger)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS exercise_logs (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  user_id           INT NOT NULL,
  exercise_type     VARCHAR(50) NOT NULL,
  duration_minutes  INT NOT NULL,
  calories_burned   DOUBLE NOT NULL,
  logged_at         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_exercise_logs_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT ck_exercise_logs_duration_positive CHECK (duration_minutes > 0),
  CONSTRAINT ck_exercise_logs_calories_nonneg CHECK (calories_burned >= 0),
  KEY ix_exercise_logs_user_logged_at (user_id, logged_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- sleep_logs  (Stage 5 — Sleep Logger)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sleep_logs (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  user_id        INT NOT NULL,
  hours_slept    DOUBLE NOT NULL,
  sleep_quality  VARCHAR(20) NOT NULL,
  logged_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_sleep_logs_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT ck_sleep_logs_hours_range CHECK (hours_slept >= 0 AND hours_slept <= 24),
  KEY ix_sleep_logs_user_logged_at (user_id, logged_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- weight_logs  (used by Progress Tracker + TrendMetric)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS weight_logs (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  user_id    INT NOT NULL,
  weight_kg  DOUBLE NOT NULL,
  logged_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_weight_logs_user_id FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT ck_weight_logs_weight_positive CHECK (weight_kg > 0),
  KEY ix_weight_logs_user_logged_at (user_id, logged_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SHOW TABLES;
