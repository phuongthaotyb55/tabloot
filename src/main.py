from collections import defaultdict

from core import find_slots
from db import get_active_watches, get_sent_keys, watch_sent
from notify import send_email


def main():
    watches = get_active_watches()
    sent = get_sent_keys()

    # email -> list of (watch, date, [new slots])
    inbox = defaultdict(list)

    for watch in watches:
        try:
            results = find_slots(watch, watch["party_size"])
        except Exception as e:
            print(f"[{watch['name']} #{watch['watch_id']}] failed: {e}")
            continue                       # one broken restaurant must not stop the rest

        for d, slots in results.items():
            new_slots = [s for s in slots if (watch["watch_id"], d, s["time"]) not in sent]               # TODO: keep only slots whose (watch_id, d, time) is NOT in sent
            if new_slots:
                inbox[watch["email"]].append((watch, d, new_slots))

    for email, found in inbox.items():
        lines =[]
        for watch, d, slots in found:
            times = ", ".join(s["time"] for s in slots)
            lines.append(f'{watch["name"]} \n {d} : {times} for {watch["party_size"]} people')   # TODO: one line like "Noto — 2026-12-05 — party of 2: 19:30, 20:00"
            
        body = "\n".join(lines)
        count = sum(len(slots) for watch, d, slots in found)
        subject = f"🍽 TabLoot: {count} new table(s) found"

        
        try:
            send_email(to = email, subject = subject, body = body)
        except Exception as e:
            print(f"Email to {email} failed: {e}")
            continue            

        for watch, d, slots in found:                  # ← only reached if the email worked
            for s in slots:
                watch_sent(watch["watch_id"], d, s["time"])

    print(f"Checked {len(watches)} watches, emailed {len(inbox)} people.")


if __name__ == "__main__":
    main()