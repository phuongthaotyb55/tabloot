import requests
from datetime import timedelta

SEVENROOMS_API_URL = "https://www.sevenrooms.com/api-yoa/availability/ng/widget/range"
RESIDIARY_API_URL = "https://www.dishcult.com/api/dishcult/getRestaurantAvailabilityForDateRange"
TIMEOUT = 10

def get_slots_sevenrooms(venue_id, party_size, start_date):
    """Returns only bookabl slots, returns [] when the date is missing (closed day or not released yet)."""
    sevenrooms_params = {
        "venue": venue_id,
        "party_size": party_size,
        "start_date": start_date,
        "num_days": 1,
        "time_slot": "12:00",
        "halo_size_interval" : 64,
        "channel": "SEVENROOMS_WIDGET"
    }
    sevenrooms_response = requests.get(SEVENROOMS_API_URL, params = sevenrooms_params, timeout = TIMEOUT)
    sevenrooms_response.raise_for_status()
    sevenrooms_data = sevenrooms_response.json()
    day = sevenrooms_data['data']['availability'].get(start_date, [])
    slots = []
    for shift in day: 
        for slot in shift["times"]:
            if slot["type"] == 'book':
                slots.append({
                    "time": slot["time"],
                    "duration": slot.get("duration","unknown"),
                    "area": slot.get("public_time_slot_description", "unknown"),
                    "cancellation_policy": slot.get("cancellation_policy","unknown")
                })
    return slots
