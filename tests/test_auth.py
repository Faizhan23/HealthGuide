from tests.conftest import login, register


def test_register_creates_user_and_redirects_to_login(client):
    resp = register(client)
    assert resp.status_code == 200
    assert b'Account created' in resp.data or b'Log In' in resp.data


def test_register_rejects_duplicate_email(client):
    register(client)
    resp = register(client, name='Someone Else')
    assert b'already exists' in resp.data


def test_register_rejects_password_without_letters_and_numbers(client):
    resp = client.post(
        '/auth/register',
        data={
            'name': 'Weak Pass',
            'email': 'weak@example.com',
            'password': '12345678',
            'confirm_password': '12345678',
        },
        follow_redirects=True,
    )
    assert b'letters and numbers' in resp.data


def test_login_with_correct_credentials_succeeds(client):
    register(client)
    resp = login(client)
    # A first-time user with no profile yet is routed to profile setup.
    assert resp.status_code == 200
    assert b'Health Profile' in resp.data or b'health_profile' in resp.data or resp.request.path.endswith(
        '/profile/setup'
    )


def test_login_with_wrong_password_fails(client):
    register(client)
    resp = login(client, password='WrongPassword1')
    assert b'Invalid email or password' in resp.data


def test_logout_requires_login(client):
    resp = client.get('/auth/logout', follow_redirects=True)
    # login_required should bounce an anonymous user to the login page.
    assert b'Please log in' in resp.data or b'Log In' in resp.data


def test_logout_clears_session(client):
    register(client)
    login(client)
    resp = client.get('/auth/logout', follow_redirects=True)
    assert b'logged out' in resp.data.lower()
    # After logout, a protected page should redirect back to login again.
    protected = client.get('/dashboard/', follow_redirects=True)
    assert b'Please log in' in protected.data or b'Log In' in protected.data


PROTECTED_ROUTES = [
    '/dashboard/',
    '/logs/meals',
    '/logs/water',
    '/logs/exercise',
    '/logs/sleep',
    '/logs/weight',
    '/suggestions/',
    '/progress/',
    '/healthlogic/',
    '/profile/',
    '/profile/edit',
    '/profile/setup',
]


def test_all_feature_routes_require_login(client):
    """Every route the app registers for a logged-in user must reject an
    anonymous visitor rather than exposing data."""
    for route in PROTECTED_ROUTES:
        resp = client.get(route, follow_redirects=True)
        assert b'Please log in' in resp.data or b'Log In' in resp.data, f'{route} did not require login'


def test_all_feature_routes_reachable_once_authenticated(auth_client):
    """Smoke test: every registered blueprint route actually resolves and
    returns 200 for a logged-in user with a completed profile. This is the
    check that would have caught the missing blueprint registrations."""
    for route in PROTECTED_ROUTES:
        resp = auth_client.get(route)
        assert resp.status_code == 200, f'{route} returned {resp.status_code}'
