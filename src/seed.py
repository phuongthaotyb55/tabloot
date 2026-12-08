import json
import os
import secrets
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from db import get_connection
from rules import DAYS

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT/"db"/"seed.json"
DEV_NAME = "kaylie"

load_dotenv()
DEV_USER_GMAIL = os.getenv("DEV_USER_GMAIL")

with open(CONFIG_PATH) as f:
    config = json.load(f)

def external_id_for(watch):
    if watch["platform"] == "sevenrooms":
        return watch["venue_id"]
    elif watch["platform"] == "nem":
        return watch["seating"]
    else:
        raise ValueError(f"Unknown platform: {watch['platform']}")

with get_connection() as conn:
    user_id = conn.execute(
        """
        INSERT INTO users (name, email, token)
        VALUES (%s, %s, %s)
        ON CONFLICT (email) DO UPDATE SET name = EXCLUDED.name
        RETURNING id
        """,
        (DEV_NAME, DEV_USER_GMAIL, secrets.token_urlsafe(16)),
    ).fetchone()["id"] # .fetchone() return one row; if nothing matches, returns None


    for watch in config["watch_list"]:
        venue_id = conn.execute(
            """
            INSERT INTO venues (name, platform, external_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (platform, external_id) DO UPDATE SET name = EXCLUDED.name
            RETURNING id
            """,
            (watch["name"], watch["platform"], external_id_for(watch))
        ).fetchone()["id"]

        days = watch.get("days")
        weekday = DAYS.index(days.lower()) if days else None  

        dates = watch.get("dates")
        dates = [date.fromisoformat(d) for d in dates] if dates else None  # "2026-11-20" -> date(2026, 11, 20)
        
        watches_id =  conn.execute(
            """
            INSERT INTO watches (user_id, venue_id, party_size, time_from, time_to, dates, weekday, weeks_ahead)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (user_id, venue_id, time_from, time_to, dates, weekday) DO UPDATE SET party_size  = EXCLUDED.party_size, weeks_ahead = EXCLUDED.weeks_ahead
            RETURNING id
            """,
            (user_id,venue_id, config["party_size"], watch["time_from"], watch["time_to"], dates, weekday, watch.get("weeks_ahead"))
        ).fetchone()["id"]

print ("Seeded")

