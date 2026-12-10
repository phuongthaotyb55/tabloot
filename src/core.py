from db import save_snapshot
from platforms import get_slots_nem, get_slots_sevenrooms
from rules import dates_for, in_window


def get_slots(watch, party_size, d):
    """Fetch all bookable slots for one watch on one date."""
    if watch["platform"] == "sevenrooms":
        return get_slots_sevenrooms(venue_id=watch["external_id"], party_size=party_size, start_date=d)
    if watch["platform"] == "nem":
        return get_slots_nem(seating=watch["external_id"], party_size=party_size, start_date=d)
    raise ValueError(f"Unknown platform: {watch['platform']}")


def find_slots(watch, party_size):
    """Return {date: [slots in the time window]} for every date this watch covers.
    Dates with no matching slots are left out."""
    results = {}
    for d in dates_for(watch):
        all_slots = get_slots(watch, party_size, d)

        try:
            save_snapshot(watch["venue_id"], d,  party_size, all_slots)
        except Exception as e:
            print(f"[{watch['name']} {d}] snapshot failed: {e}")
     
        good_slots = in_window(all_slots, watch["time_from"], watch["time_to"])
        if good_slots:
            results[str(d)] = good_slots
    return results

#print(find_slots({"name": "ardfern", "venue_id": "ardfern", "platform": "sevenrooms", "days": "sunday", "weeks_ahead": 2, "from": "10:00", "to": "14:00"}, 2))