# Database Design

## Overview

QuenchAtlas uses PostgreSQL to consolidate heterogeneous superconducting magnet test datasets into a structured relational model.

## Data Model

The database separates laboratory information, magnet metadata, test campaigns, experimental quench events and ingestion records to reduce redundancy and maintain referential integrity.

## Design Decisions

- Primary and foreign keys enforce entity relationships.
- Composite uniqueness constraints prevent duplicate quench events within the same test campaign.
- Measurement values are stored in standardised units: amperes and kelvin.
- Database constraints reject structurally invalid and non-finite measurements.
- Original input records are preserved using JSONB for data provenance and validation traceability.
- Ingestion records are retained independently of whether experimental events are accepted or rejected.
- Indexes support common analytical queries.

## Assumptions and Limitations

Magnet and campaign identifiers are assumed to be globally unique in the synthetic dataset. The model stores summarised quench events rather than high-frequency experimental signals.

Database constraints ensure basic data integrity but do not constitute scientifically validated magnet qualification criteria.

The database is designed as a small-scale, reproducible research software prototype, rather than a production laboratory information management system.
