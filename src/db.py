import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

from rules import DAYS

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row) # Return the factory that build each row as dict i.e row["id"], if row_factory = namedtuple_row -> row[0] 

def row_to_watch(row):
    watch = {
        "watch_id":   row["watch_id"],
        "name":       row["venue_name"],
        "platform":   row["platform"],
        "time_from":  row["time_from"].strftime("%H:%M"),          # datetime.time(17, 0) -> "17:00"
        "time_to":    row["time_to"].strftime("%H:%M"),
        "party_size": row["party_size"],
        "email":      row["email"],
        "user_name":  row["user_name"],
        "active":     row["active"],
        "venue_id":   row["venue_id"]
    }


    watch["external_id"] = row["external_id"]

    if row["dates"] is not None:
        watch["dates"] = [d.strftime("%Y-%m-%d") for d in row["dates"]]        # [date(2026,11,20)] -> ["2026-11-20"]
    else:
        watch["days"] = DAYS[row["days"]]         # 6 -> "sunday"
        watch["weeks_ahead"] = row["weeks_ahead"]
    return watch


def get_active_watches():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT 
                w.id AS watch_id,
                v.name AS venue_name,
                v.platform,
                w.time_from,
                w.time_to,
                w.party_size,
                u.email,
                u.name AS user_name,
                w.dates,
                w.weekday AS days,
                w.weeks_ahead,
                v.external_id,
                w.active,
                v.id AS venue_id
            FROM watches AS  w 
            LEFT JOIN users AS u 
                ON w.user_id = u.id 
            LEFT JOIN venues AS v 
                ON v.id = w.venue_id 
            WHERE w.active = True
            ORDER BY w.dates;
            """
        ).fetchall() # .fetchall() returns a list a rows; if nothing matches, return empty list []
    return [row_to_watch(r) for r in rows]

def get_venues():
    with get_connection() as conn:
        venues_list = conn.execute(
            """
            SELECT *
            FROM venues
            ORDER BY name;
            """
        ).fetchall()
        return venues_list

def get_user_watches(user_id):
    with get_connection() as conn:
        user_watches = conn.execute(
            """
            SELECT 
                w.id AS watch_id,
                v.name AS venue_name,
                v.platform,
                w.time_from,
                w.time_to,
                w.party_size,
                u.email,
                u.name AS user_name,
                w.dates,
                w.weekday AS days,
                w.weeks_ahead,
                v.external_id,
                w.active 
            FROM watches AS  w 
            LEFT JOIN users AS u 
                ON w.user_id = u.id 
            LEFT JOIN venues AS v 
                ON v.id = w.venue_id 
            WHERE w.user_id = %s
            ORDER BY w.dates;
            """,
            (user_id,),
        ).fetchall()
        return [row_to_watch(r) for r in user_watches]

def delete_watch(watch_id, user_id):
    with get_connection() as conn:
        deleted_watch = conn.execute(
            """
            DELETE FROM watches
            WHERE id = %s AND user_id = %s 
            """,
            (watch_id, user_id)
        ) 
        return deleted_watch.rowcount # 1 = deleted, 0 = no such watch for this user

def set_watch_active(watch_id, user_id, active):
    with get_connection() as conn:
        activated_watch = conn.execute(
            """
            UPDATE watches 
            SET active = %s
            WHERE id = %s AND user_id = %s
            """,
            (active, watch_id, user_id)
        )
        return activated_watch.rowcount

def add_watch(user_id, venue_id, party_size, time_from, time_to, dates, weekday, weeks_ahead):
    with get_connection() as conn:
        added_watch = conn.execute(
            """
            INSERT INTO watches (user_id, venue_id, party_size, time_from, time_to, dates, weekday, weeks_ahead)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (user_id, venue_id, party_size, time_from,time_to,  dates,weekday, weeks_ahead)
        ).fetchone()["id"]
        return added_watch

def get_user_by_token(token):
    with get_connection() as conn:
        user_by_token = conn.execute(
            """
            SELECT 
                id,
                name,
                email
            FROM users
            WHERE token = %s

            """,
            (token,)
        ).fetchone()
        return user_by_token
    
def get_user_by_id(user_id):
    with get_connection() as conn:
        user_by_id = conn.execute(
            """
            SELECT 
                id,
                name,
                email
            FROM users
            WHERE id = %s
            """,
            (user_id,)
        ).fetchone()
        return user_by_id

def get_sent_keys():
    with get_connection() as conn:
        sent_key = conn.execute(
            """
            SELECT 
                watch_id,
                slot_date,
                slot_time
            FROM sent
            """
        ).fetchall()
        return {(r["watch_id"], r["slot_date"].isoformat(), r["slot_time"].strftime("%H:%M"))
                for r in sent_key
            } # returns set of tuples
    
def watch_sent(watch_id, slot_date, slot_time):
    with get_connection() as conn:
        sent_watch = conn.execute(
            """
            INSERT INTO sent (watch_id, slot_date, slot_time)
            VALUES (%s,%s,%s)
            ON CONFLICT (watch_id, slot_date, slot_time) DO NOTHING
            RETURNING (watch_id, slot_date, slot_time)
            """,
            (watch_id, slot_date, slot_time)
        )
        return sent_watch.rowcount

    
def record_check_and_save_snapshot(venue_id, slot_date, party_size, slots, error=None):
    status = 'error' if error else 'ok'           
    slot_count = len(slots)      

    with get_connection() as conn, conn.cursor() as cur:
        check_id = cur.execute(
            """
            INSERT INTO checks (venue_id, slot_date, party_size, status, slot_count, error)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (venue_id, slot_date, party_size, status, slot_count, error),         
        ).fetchone()["id"]  

        if slots:
            rows = [(venue_id, slot_date, s["time"], party_size, check_id) for s in slots]    
            cur.executemany(
                """
                INSERT INTO snapshots (venue_id, slot_date, slot_time, party_size, check_id)
                VALUES (%s, %s, %s, %s, %s)
                """,
                rows,
            )
    return check_id

#DEV_USER_GMAIL  = os.getenv("DEV_USER_GMAIL")
# def get_dev_user():
#     with get_connection() as conn:
#         user = conn.execute(
#             """
#             SELECT 
#                 id,
#                 name
#             FROM users
#             WHERE email = %s
#             """,
#             (DEV_USER_GMAIL ,), 
#         ).fetchone()
#         if user is None:
#             raise RuntimeError("No user with email DEV_USER_GMAIL")
#         return user