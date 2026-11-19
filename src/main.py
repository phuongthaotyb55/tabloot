import json
from platforms import get_slots_sevenrooms, get_slots_nem
from rules import in_window, dates_for

with open("config.json") as f:
    config = json.load(f)

for watch in config["watch_list"]:
    for d in dates_for(watch):
        if watch['platform'] == "sevenrooms":
            slots = get_slots_sevenrooms(venue_id= watch["venue_id"], party_size=config["party_size"], start_date=d)
        elif watch['platform'] == "nem":
            slots = get_slots_nem(seating = watch["seating"], party_size= config["party_size"], start_date= d)
        else:
            continue

        good_slots = in_window(slots, watch["from"], watch["to"])
        if good_slots: 
            print("-", watch["name"].upper(), ":", d)
            print(" ",[(s['time'], s['area']) for s in good_slots])
            print(" ","Duration:", good_slots[0]['duration'])
            print(" ","Cancellation Policy:", good_slots[0]['cancellation_policy'],"\n")

