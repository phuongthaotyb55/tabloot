import json
from platforms import get_slots_sevenrooms, get_slots_nem
from rules import in_window, dates_for
from notify import send
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT/"config.json"
SENT_FILE = ROOT/"seen"/"sent.json"

with open(CONFIG_FILE) as f:
    config = json.load(f)

def load_sent():
    if not SENT_FILE.exists():
        return set()
    with open(SENT_FILE) as f:
        return {tuple(item) for item in json.load(f)} # a list of lists -> a set of tuples (JSON has no tuples/sets )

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
            times = ", ".join(f"{s['time']} ({s['area']})" for s in good_slots)
            body = (
                f"{d}: {times}\n"
                f"Duration: {good_slots[0]['duration']}\n"
                f"Cancellation: {good_slots[0]['cancellation_policy']}"
            )
            send(body, title=f"Table at {watch['name']}", priority="high", tags=["fork_and_knife"])


