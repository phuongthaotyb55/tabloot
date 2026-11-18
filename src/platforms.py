import requests

SEVENROOMS_API_URL = "https://www.sevenrooms.com/api-yoa/availability/ng/widget/range"

def get_slots_sevenrooms(venue_id, party_size, start_date):
    """Returns only bookabl slots, returns [] when the date is missing (closed day or not released yet)."""
    params = {
        "venue": venue_id,
        "party_size": party_size,
        "start_date": start_date,
        "num_days": 1,
        "channel": "SEVENROOMS_WIDGET"
    }
    response = requests.get(SEVENROOMS_API_URL, params = params, timeout = 10)
    response.raise_for_status()
    data = response.json()
    day = data['data']['availability'].get(start_date, [])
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