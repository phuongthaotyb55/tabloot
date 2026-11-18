import json
from platforms import get_slots_sevenrooms
from rules import in_window, dates_for

with open("config.json") as f:
    config = json.load(f)

for watch in config["watch_list"]:
    for d in dates_for(watch):
        slots = get_slots_sevenrooms(venue_id= watch["venue_id"], party_size=config["party_size"], start_date=d)
        good = in_window(slots, watch["from"], watch["to"])
        print(watch["name"], d, good)