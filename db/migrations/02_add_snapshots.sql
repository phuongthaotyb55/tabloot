CREATE TABLE snapshots(
    id BIGSERIAL PRIMARY KEY,
    venue_id INTEGER NOT NULL REFERENCES venues(id),
    slot_date DATE NOT NULL,
    slot_time TIME NOT NULL,
    party_size INTEGER NOT NULL,
    time_checked TIMESTAMPTZ NOT NULL DEFAULT now()
);