import logging
import os

from flask import Flask, jsonify

from app.config import get_config
from app.extensions import bcrypt, csrf, db, login_manager, migrate


def create_app(config_name=None):

    app = Flask(__name__)

    _configure_app(app, config_name)
    _init_extensions(app)
    _register_models()
    _register_blueprints(app)
    _register_error_handlers(app)

    return app


def _configure_app(app, config_name):
    """Load the resolved configuration object into the Flask app and set up logging."""
    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    try:
        app.config.from_object(get_config(config_name))
    except ValueError as exc:
        raise RuntimeError(f"Failed to configure HealthGuide: {exc}") from exc

    logging.basicConfig(
        level=logging.DEBUG if app.config.get("DEBUG") else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def _init_extensions(app):
    """Bind every Flask extension declared in ``app.extensions`` to this app."""
    db.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    login_manager.init_app(app)


def _register_models():
  
    from app.models import health_profile, user  # noqa: F401


def _register_blueprints(app):

    try:
        from app.auth import auth_bp
        app.register_blueprint(auth_bp)
    except ImportError:
        app.logger.debug("auth blueprint not available yet; skipping registration.")

    try:
        from app.profile import profile_bp
        app.register_blueprint(profile_bp)
    except ImportError:
        app.logger.debug("profile blueprint not available yet; skipping registration.")


def _register_error_handlers(app):
  
    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify(error="Resource not found."), 404

    @app.errorhandler(403)
    def handle_forbidden(error):
        return jsonify(error="You do not have permission to access this resource."), 403

    @app.errorhandler(500)
    def handle_server_error(error):
        db.session.rollback()
        app.logger.exception("Unhandled server error: %s", error)
        return jsonify(error="An unexpected error occurred."), 500

    @app.errorhandler(Exception)
    def handle_unexpected_exception(error):
        db.session.rollback()
        app.logger.exception("Unhandled exception: %s", error)
        return jsonify(error="An unexpected error occurred."), 500