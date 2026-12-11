DROP TABLE IF EXISTS sent, watches, venues, users, snapshots CASCADE; 
CREATE TABLE users(
    id SERIAL PRIMARY KEY, -- SERIAL: auto incrementing PK
    name TEXT NOT NULL, 
    email TEXT NOT NULL UNIQUE, -- required, no 2 users with the same email
    token TEXT NOT NULL UNIQUE, -- required and each must be unique
    created_at TIMESTAMPTZ NOT NULL DEFAULT now() -- timestamp with time zone
);


CREATE TABLE venues(
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL, -- Same restaurant name but different branches 
    platform TEXT NOT NULL CHECK(platform IN ('sevenrooms', 'resdiary', 'nem')),
    external_id TEXT NOT NULL, --'notouk' 
    UNIQUE(platform, external_id) 
);

CREATE TABLE watches(
    id SERIAL PRIMARY KEY, 
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, -- Remove all the watches of that user if that user deletes the account
    venue_id INTEGER NOT NULL REFERENCES venues(id) ON DELETE RESTRICT, -- Refuse the delete of venues if any on-going watch still uses venue
    party_size SMALLINT NOT NULL CHECK(party_size BETWEEN 1 and 20),
    time_from TIME NOT NULL, -- HH:MM
    time_to TIME NOT NULL CHECK(time_to > time_from), -- HH:MM
    dates DATE[] ,  -- List of dates ["2026-11-20", "2026-11-27"]
    weekday SMALLINT CHECK (weekday BETWEEN 0 AND 6), -- Mon: 0 -> Sun: 6 (Python)
    weeks_ahead SMALLINT CHECK (weeks_ahead BETWEEN 1 and 42),
    active BOOLEAN NOT NULL DEFAULT True,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CHECK (
       (dates IS NOT NULL AND cardinality(dates) > 0 AND weekday IS NULL AND weeks_ahead IS NULL)   -- cardinality(): counts no. of items inside one array 
    OR (dates IS NULL AND weekday IS NOT NULL AND weeks_ahead IS NOT NULL)  --
    ),

    UNIQUE NULLS NOT DISTINCT (user_id, venue_id,time_from, time_to, dates, weekday)
    
);


CREATE TABLE sent(
    watch_id INTEGER NOT NULL REFERENCES watches(id) ON DELETE CASCADE, -- Remove the watch's sent history here if deleting the watch in watches
    slot_date DATE, -- '2026-11-20'
    slot_time TIME NOT NULL, -- '11:00'
    sent_at TIMESTAMPTZ NOT NULL DEFAULT now(), -- '2026-11-19 16:01:00+00'
    PRIMARY KEY (watch_id, slot_date, slot_time) -- don’t email the same slot twice (Python set of tuples)
);
