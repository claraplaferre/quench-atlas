# Project Scope

## Problem Statement

Experimental datasets originating from different laboratories may use heterogeneous file formats, naming conventions, measurement units and data structures. These inconsistencies can complicate data integration, quality assessment and scientific analysis.

## Proposed Solution

QuenchAtlas provides a reproducible data processing workflow for importing, normalising, validating and storing synthetic superconducting magnet test data in a relational database.

## Intended Users

Researchers, scientific software engineers and data analysts working with experimental datasets.

## In Scope

- Synthetic magnet training data generation.
- CSV and JSON data ingestion.
- Measurement unit normalisation.
- Data quality validation and source traceability.
- PostgreSQL relational database design.
- Reproducible statistical analysis.
- Automated software testing.

## Out of Scope

- Real-time magnet control.
- Physical simulation of superconducting magnets.
- Actual magnet qualification or acceptance decisions.
- Production-scale infrastructure.
- Real or confidential CERN experimental data.

## Success Criteria

- Both laboratory formats can be imported successfully.
- Invalid records are identified and reported.
- Repeated imports do not introduce duplicate experimental events.
- Valid data can be queried through SQL.
- Statistical results can be reproduced.
- Automated tests validate the core functionality.
