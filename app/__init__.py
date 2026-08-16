import os

import click
from flask import Flask, redirect, url_for
from flask_login import current_user

from app.config import config
from app.extensions import bcrypt, csrf, db, login_manager, migrate


def create_app(config_name=None):
    """Application factory. Builds and fully configures a Flask app instance
    for the given config name ('development', 'testing', 'production')."""
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'default')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # --- initialize extensions with this app instance ---
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # --- register blueprints ---
    from app.auth.routes import auth_bp
    from app.profile.routes import profile_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)

    # --- make sure models are imported so SQLAlchemy/Flask-Migrate can see them ---
    from app.models import HealthProfile, User  # noqa: F401

    @app.shell_context_processor
    def make_shell_context():
        """Lets `flask shell` auto-import db/User/HealthProfile for quick debugging."""
        return {'db': db, 'User': User, 'HealthProfile': HealthProfile}

    @app.cli.command('init-db')
    def init_db_command():
        """`flask init-db` - quick local setup: creates all tables directly
        from the models without generating a migration. Fine for first-time
        setup or a throwaway dev database; use `flask db migrate/upgrade`
        (Flask-Migrate) instead once the schema needs to evolve safely."""
        db.create_all()
        click.echo('Database tables created.')

    @app.route('/')
    def index():
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if current_user.health_profile is None:
            return redirect(url_for('profile.setup'))
        return redirect(url_for('profile.view'))

    return app
