CREATE TABLE laboratories (
    lab_id VARCHAR(30) PRIMARY KEY,
    name VARCHAR(150) NOT NULL
);

CREATE TABLE magnets (
    magnet_id VARCHAR(30) PRIMARY KEY,
    magnet_type VARCHAR(50) NOT NULL
);

CREATE TABLE test_campaigns (
    campaign_id VARCHAR(30) PRIMARY KEY,

    lab_id VARCHAR(30) NOT NULL
        REFERENCES laboratories(lab_id),

    magnet_id VARCHAR(30) NOT NULL
        REFERENCES magnets(magnet_id),

    test_date DATE NOT NULL
);

CREATE TABLE quench_events (
    event_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    campaign_id VARCHAR(30) NOT NULL
        REFERENCES test_campaigns(campaign_id),

    quench_number INTEGER NOT NULL
        CHECK (quench_number > 0),

    quench_current_a DOUBLE PRECISION NOT NULL
        CHECK (
            quench_current_a > 0
            AND quench_current_a < 'Infinity'::float8
        ),

    temperature_k DOUBLE PRECISION NOT NULL
        CHECK (
            temperature_k > 0
            AND temperature_k < 'Infinity'::float8
        ),

    UNIQUE (campaign_id, quench_number)
);

CREATE TABLE ingestion_records (
    record_id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    event_id BIGINT
        REFERENCES quench_events(event_id),

    source_file TEXT NOT NULL,

    source_row INTEGER NOT NULL
        CHECK (source_row > 0),

    raw_payload JSONB NOT NULL,

    validation_status VARCHAR(20) NOT NULL
        CHECK (
            validation_status IN (
                'accepted',
                'rejected',
                'duplicate'
            )
        ),

    error_details TEXT,

    imported_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_campaigns_magnet
    ON test_campaigns(magnet_id);

CREATE INDEX idx_campaigns_lab
    ON test_campaigns(lab_id);

CREATE INDEX idx_ingestion_status
    ON ingestion_records(validation_status);

CREATE INDEX idx_ingestion_event
    ON ingestion_records(event_id);
