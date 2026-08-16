from datetime import datetime, timezone

from flask_login import UserMixin

from app.extensions import bcrypt, db, login_manager


class User(db.Model, UserMixin):
    """A registered HealthGuide user (auth identity only).

    Health data lives separately on HealthProfile — kept as a 1:1 relation
    so the users table stays small and auth-focused.
    """

    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    health_profile = db.relationship(
        'HealthProfile',
        backref='user',
        uselist=False,
        cascade='all, delete-orphan',
    )

    def set_password(self, plain_password):
        """Hash and store a plaintext password. Never store plaintext directly."""
        self.password_hash = bcrypt.generate_password_hash(plain_password).decode('utf-8')

    def check_password(self, plain_password):
        """Verify a plaintext password attempt against the stored bcrypt hash."""
        return bcrypt.check_password_hash(self.password_hash, plain_password)

    def __repr__(self):
        return f'<User id={self.id} email={self.email}>'


@login_manager.user_loader
def load_user(user_id):
    """Flask-Login calls this on every request to reload the logged-in user
    from the session-stored id."""
    return User.query.get(int(user_id))
