import app as app_module
import pytest


def test_logged_out_visitor_is_sent_to_no_access(client):
    response = client.get("/watches") 
    
    assert response.status_code == 302 # 302 = redirect
    assert response.headers["Location"].endswith("/no-access")

def test_good_login_link_logs_in(client, monkeypatch):
    monkeypatch.setattr(app_module, "get_user_by_token",
                        lambda token: {"id": 1, "name": "Sally", "email": "sally@example.com"})

    response = client.get("/u/goodtoken")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/watches")

    with client.session_transaction() as s:       
        assert s["user_id"] == 1

def test_bad_login_link_gives_404(client, monkeypatch):
    monkeypatch.setattr(app_module, "get_user_by_token", lambda token: None)

    response = client.get("/u/wrongtoken")
    
    assert response.status_code == 404


def test_good_login_that_has_one_watch(logged_in, monkeypatch):
    monkeypatch.setattr(app_module, "get_user_watches", lambda user_id: [
        {"watch_id": 7, "name": "Noto", "time_from": "18:00", "time_to": "21:00",
         "party_size": 2, "active": True, "dates": ["2026-12-20"]}
    ])
    monkeypatch.setattr(app_module, "get_venues", lambda: [])

    response = logged_in.get("/watches")

    assert response.status_code == 200
    assert "Noto" in response.get_data(as_text=True)
    


def test_delete_passes_user_id(logged_in, monkeypatch):
    calls = []
    monkeypatch.setattr(app_module, "delete_watch",
                        lambda watch_id, user_id: calls.append((watch_id, user_id)) or 1)

    response = logged_in.post("/watches/7/delete")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/watches")
    assert calls == [(7, 1)]       



def test_logged_out_visitor_can_use_check_page(client, monkeypatch):
    monkeypatch.setattr(app_module, "get_venues", lambda: [])

    response = client.get("/")

    assert response.status_code == 200