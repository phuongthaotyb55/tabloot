from datetime import date, timedelta

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

def in_window(slots, start, end):
    """Returns slots within the needed time"""
    return [s for s in slots if start <= s['time'] <= end]

def next_target_day(target_day, weeks_ahead, today= None):
    """Return the next `weeks_ahead` dates that fall on `target_day` (0 = Monday ... 6 = Sunday) starting from today."""
    list_of_target_days = []
    if today is None:
        today = date.today()
    first = today + timedelta(days= (target_day - today.weekday()) %7)

    for i in range(weeks_ahead):
        list_of_target_days.append((first+ timedelta(weeks = i)).isoformat())
    return list_of_target_days

def dates_for(watch, today= None):
    """Return the list of dates to check for one watch"""
    if today is None:
        today = date.today()

    if "dates" in watch:
        return [days for days in watch["dates"] if days  >= today.isoformat()] 
    day_number = DAYS.index(watch['days'].lower())
    return next_target_day(day_number, watch["weeks_ahead"], today)

