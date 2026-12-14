import pytest
import requests

import core

WATCH = {
    "name": "noto",
    "venue_id": 3,
    "platform": "sevenrooms",
    "external_id": "notouk",
    "dates": ["2099-01-01"],
    "time_from": "18:00",
    "time_to": "20:00",
} 


def test_find_slots_logs_ok_check_and_filters(monkeypatch):
    # Arrange
    calls = []
    fake_slots = [{"time": "12:00"}, {"time": "19:00"}]          
    monkeypatch.setattr(core, "get_slots", lambda watch, party_size, d: fake_slots)         
    monkeypatch.setattr(core, "record_check_and_save_snapshot",
                        lambda *args: calls.append(args))       

    # Act
    result = core.find_slots(WATCH, 2)                                                 

    # Assert
    assert calls == [(3, "2099-01-01", 2, fake_slots, None)] 
    assert result == {"2099-01-01": [{"time":"19:00"}]}     


def test_find_slots_logs_error_and_reraises(monkeypatch):
    # Arrange
    calls = []

    def broken_get_slots(watch, party_size, d):
        raise requests.HTTPError("502 Bad Gateway")

    monkeypatch.setattr(core, "get_slots", broken_get_slots)
    monkeypatch.setattr(core, "record_check_and_save_snapshot", lambda *args: calls.append(args))

    # Act + Assert: it must re-raise
    with pytest.raises(requests.HTTPError, match="502"):
        core.find_slots(WATCH, 2)                      

    # Assert: the failure was logged first
    assert calls == [(3, "2099-01-01", 2, [], "502 Bad Gateway")]     