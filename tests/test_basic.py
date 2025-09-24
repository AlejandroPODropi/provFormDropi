import pytest
from app import create_app

@pytest.fixture
def app():
    app = create_app('development')
    app.config['TESTING'] = True
    return app

@pytest.fixture
def client(app):
    return app.test_client()

def test_health_check(client):
    resp = client.get('/health')
    assert resp.status_code == 200
    assert b'"status": "UP"' in resp.data or b'UP' in resp.data

def test_home_redirect(client):
    resp = client.get('/')
    # Debe redirigir a login o dashboard según sesión
    assert resp.status_code in (301, 302, 200) 