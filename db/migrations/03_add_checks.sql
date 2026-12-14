CREATE TABLE checks(
    id BIGSERIAL PRIMARY KEY,
    venue_id INTEGER NOT NULL REFERENCES venues(id),
    slot_date DATE NOT NULL,
    party_size INTEGER NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('ok', 'error')),
    slot_count INTEGER NOT NULL CHECK(slot_count >= 0),
    error TEXT,
    checked_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CHECK(
        (status = 'ok' AND error IS NULL)
    OR (status = 'error' AND error IS NOT NULL)
    )
);

ALTER TABLE snapshots
ADD check_id BIGINT REFERENCES checks(id);

