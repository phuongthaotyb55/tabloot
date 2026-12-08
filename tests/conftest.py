import pytest

import app as app_module


@pytest.fixture
def client():
    app = app_module.app
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False     
    app.secret_key = "test-secret"             
    return app.test_client()                

@pytest.fixture
def logged_in(client, monkeypatch):
    monkeypatch.setattr(app_module, "get_user_by_id", lambda user_id: {"id": 1, "name": "Sally", "email": "sally@example.com"})
    with client.session_transaction() as s:   
        s["user_id"] = 1
    return client



