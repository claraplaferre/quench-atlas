
# System Architecture

## Design Principles

- Separation of concerns.
- Modular scientific computation.
- Reproducible experimental workflows.
- Data integrity and traceability.
- Explicit error handling.
- Automated software verification.

## Architectural Layers

### Data Acquisition

The extraction module reads heterogeneous CSV
and JSON experimental sources.

### Data Processing

Transformation and validation modules normalise
field names, measurement units and data types.

Invalid records are rejected with explicit
validation errors.

### Persistence

PostgreSQL stores normalised experimental events,
laboratory metadata, magnet metadata, campaigns
and ingestion audit records.

Transactions, uniqueness constraints and foreign
keys protect relational data integrity.

### Scientific Computing

Independent modules implement non-linear regression,
robust anomaly detection and paired statistical
comparison.

### Service Layer

The service layer orchestrates scientific
computations and prepares JSON-compatible results.

### Application Layer

FastAPI exposes read-only HTTP endpoints.
The frontend retrieves analytical results
and renders interactive scientific visualisations.

## Reliability and Traceability

- Transactional ingestion.
- Duplicate event prevention.
- Conflicting measurement detection.
- Structured ingestion audit records.
- Explicit statistical fit status.
- Database health checking.
- Controlled API error responses.
- Isolated integration testing.

## Architectural Trade-offs

The application prioritises clarity and
reproducibility over large-scale performance.

Statistical results are computed on demand.

Caching, distributed processing, authentication
and production observability infrastructure
remain outside the current implementation.
