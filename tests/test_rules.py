from rules import in_window
import pytest
from datetime import date
from rules import in_window, next_target_day, dates_for

TODAY = date(2026,12,2)

def test_in_window_keeps_slots_inside_the_window():
    slots = [{"time": "17:30"}, {"time": "19:00"}, {"time": "21:30"}]
    result = in_window(slots, "18:00", "21:00")
    assert result == [{"time": "19:00"}]

def test_in_window_includes_start_and_end_exactly():
    slots = [{"time": "18:00"}, {"time" : "21:00"}]
    result = in_window(slots, "18:00", "21:00")
    assert result == [{"time": "18:00"},{"time" : "21:00"}]

def test_in_window_returns_empty_when_nothing_matches():
    slots = [{"time": "09:00"}, {"time": "12:00"}, {"time": "17:59"}]
    result = in_window(slots, "18:00", "21:00")
    assert result == []

def test_in_window_handles_empty_list():
    slots = []
    result = in_window(slots, "18:00", "21:00")
    assert result == []

def test_in_window_keeps_extra_slot_fields():
    slots = [{"time": "18:00", "area" : "any" , "duration": 90}]
    result = in_window(slots, "18:00", "21:00")
    assert result == [{"time": "18:00", "area" : "any" , "duration": 90}]

@pytest.mark.xfail(reason="in_window compares times as strings so '9:30' is after '14:00'")
def test_in_window_with_single_digit_hour():
    slots = [{"time": "9:30"}]
    assert in_window(slots, "09:00", "14:00") == [{"time": "9:30"}] 

def test_next_target_day_later_this_week():
    result = next_target_day(6,3, TODAY)
    assert result == ["2026-12-06","2026-12-13","2026-12-20"]

def test_next_target_day_earlier_weekday_rolls_to_next_week():
    result = next_target_day(0,2, TODAY)
    assert result == ["2026-12-07", "2026-12-14"]

def test_next_target_day_same_weekday_includes_today():
    result = next_target_day(2,3, TODAY)
    assert result == ["2026-12-02","2026-12-09","2026-12-16"]
    
def test_dates_for_drops_past_dates():
    watch = {"dates": ["2026-11-30", "2026-12-02", "2026-12-25"]}
    result = dates_for(watch, TODAY)
    assert result == ["2026-12-02", "2026-12-25"]

def test_dates_for_weekly_mode():
    watch = {"days": "wednesday" ,"weeks_ahead":2}
    result = dates_for(watch, TODAY)
    assert result == ["2026-12-02", "2026-12-09"]

def test_dates_for_day_name_is_case_insensitive():
    watch = {"days": "WednEsday" ,"weeks_ahead":2}
    result = dates_for(watch, TODAY)
    assert result == ["2026-12-02", "2026-12-09"]
    