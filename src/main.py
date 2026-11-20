import json

from notify import send_ntfy
from pathlib import Path
from core import find_slots

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT/"config.json"
SENT_PATH = ROOT/"seen"/"sent.json"
SENT_PATH.parent.mkdir(exist_ok=True)

with open(CONFIG_PATH) as f:
    config = json.load(f)

def load_sent():
    if not SENT_PATH.exists() or SENT_PATH.stat().st_size == 0:
        return set()
    with open(SENT_PATH) as f:
        return {tuple(item) for item in json.load(f)} # a list of lists -> a set of tuples (JSON has no tuples/sets )

def save_sent(sent_file):
    with open(SENT_PATH,"w") as f:
        return json.dump(sorted(sent_file), f, indent =2) # set of tuples -> sorted list

sent_file = load_sent()
for watch in config["watch_list"]:
    try:
        for d, good_slots in find_slots(watch, config["party_size"]).items():
            new_slots = [s for s in good_slots if (watch["name"],str(d), s["time"]) not in sent_file]
            if new_slots: 
                times = ", ".join(f"{s['time']} ({s['area']})" for s in new_slots)
                body = (
                    f"{d}: {times}\n"
                    f"Duration: {new_slots[0]['duration']}\n"
                    f"Cancellation: {new_slots[0]['cancellation_policy']}"
                )
                send_ntfy(body, title=f"Table at {watch['name']}", priority="high", tags=["fork_and_knife"])

                for s in new_slots: # store new_slots into sent_file after POST to ntfy succesfully
                    sent_file.add((watch["name"], str(d), s["time"]))
    
    except Exception as e:
        print(f"[{watch['name']}] failed: {e}")   

save_sent(sent_file)
