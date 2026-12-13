
# QuenchAtlas

### Scientific Data Engineering & Statistical Analysis

QuenchAtlas is an end-to-end scientific software
prototype for the ingestion, validation, modelling
and exploration of synthetic superconducting magnet
training experiments.

The project combines reproducible scientific
computing, applied statistics, relational database
engineering and automated software quality assurance.

## Project Motivation

Experimental scientific environments generate
heterogeneous data that must be validated,
normalised, stored and analysed reliably.

QuenchAtlas explores how a scientific software
platform can integrate these responsibilities
within a reproducible and traceable workflow.

## Key Features

- Heterogeneous CSV and JSON data ingestion.
- Schema normalisation and unit conversion.
- Data quality validation and error traceability.
- PostgreSQL relational database.
- Idempotent experimental event ingestion.
- Reproducible synthetic data generation.
- Non-linear statistical parameter estimation.
- Robust statistical anomaly detection.
- Paired laboratory comparison.
- Interactive scientific dashboard.
- Read-only REST API.
- Automated unit and integration testing.
- GitHub Actions continuous integration configuration.

## System Architecture

```mermaid
flowchart TD
    A[Synthetic Experimental Data] --> B[CSV and JSON Sources]
    B --> C[Extraction]
    C --> D[Transformation]
    D --> E[Validation]
    E --> F[PostgreSQL]
    E --> G[Ingestion Audit Records]
    G --> F
    F --> H[Scientific Analysis]
    H --> I[Non-linear Regression]
    H --> J[Anomaly Detection]
    H --> K[Laboratory Comparison]
    I --> L[Scientific Service Layer]
    J --> L
    K --> L
    L --> M[FastAPI]
    M --> N[Interactive Dashboard]
    H --> O[Jupyter Notebook]
```

## Experimental Dataset

The synthetic experiment represents 20 dipole
magnets tested across two laboratory environments.

| Parameter | Value |
|---|---:|
| Magnets | 20 |
| Laboratories | 2 |
| Experimental campaigns | 40 |
| Original experimental events | 800 |
| Raw input records | 814 |
| Validated unique events | 786 |
| Data completeness | 98.25% |
| Injected magnet-level anomalies | 2 |

The generator deliberately introduces missing values,
invalid measurements, invalid dates, duplicate
records and conflicting observations.

Scientific anomalies are preserved for downstream
statistical investigation rather than removed
during data validation.

## Scientific Methodology

### Non-linear Regression

Magnet training behaviour is represented using
an exponential saturation model:

$$
I(n) = I_{\infty} - A e^{-n/\tau}
$$

Where:

- $I_{\infty}$: estimated asymptotic current.
- $A$: training amplitude.
- $\tau$: characteristic training constant.
- $n$: quench number.

Model evaluation includes residual diagnostics,
parameter confidence intervals, RMSE, MAE and
coefficient of determination.

### Statistical Anomaly Detection

Magnet-level anomalies are investigated using
the median absolute deviation and modified Z-score.

$$
M_i = \frac{0.67448975(x_i-\tilde{x})}{MAD}
$$

Observations exceeding an absolute modified
Z-score threshold of 3.5 are flagged for
further investigation.

Evaluation against synthetic ground truth includes
precision, recall, F1-score and threshold
sensitivity analysis.

### Laboratory Comparison

A paired experimental design compares estimated
asymptotic currents between laboratories.

The methodology includes:

- Shapiro-Wilk normality assessment.
- Two-sided paired t-test.
- Wilcoxon signed-rank test.
- Confidence interval estimation.
- Cohen's dz effect size.
- Bland-Altman agreement analysis.

Detailed results and methodological limitations
are available in the scientific notebook:

[Scientific Analysis Notebook](notebooks/01_magnet_training_analysis.ipynb)


## Experimental Results

| Metric | Result |
|---|---:|
| Data completeness | 98.25% |
| Magnets evaluated | 20 |
| True positives | 2 |
| False positives | 0 |
| False negatives | 0 |
| Precision | 1.00 |
| Recall | 1.00 |
| F1-score | 1.00 |
| Simulated laboratory offset | -100 A |
| Estimated laboratory difference | -96.5 A |
| Absolute estimation error | 3.5 A |
| 95% confidence interval | [-178.9, -14.1] A |
| Paired t-test p-value | 0.0242 |
| Cohen's dz | -0.548 |

The anomaly detection method identified both injected
magnet-level anomalies (MAG-007 and MAG-014).

The estimated laboratory difference was consistent
with the simulated systematic offset.

These results demonstrate the behaviour of the
implemented methodology on a single controlled
synthetic dataset. They do not establish
generalisation to real experimental measurements.

## Data Quality and Observability

The ingestion pipeline maintains traceability
through structured audit records containing:

- Source file and source row.
- Original input payload.
- Validation status.
- Associated experimental event.
- Error details.
- Ingestion timestamp.

Duplicate ingestion is handled without creating
duplicate experimental events.

The application provides a database health endpoint,
controlled HTTP error responses and server-side
logging of selected failures.

These features support data quality monitoring,
failure diagnosis and operational transparency.

The current implementation does not provide
production-grade distributed tracing, metrics
collection or automated alerting.

## Technology Stack

| Domain | Technologies |
|---|---|
| Programming | Python, JavaScript |
| Scientific computing | NumPy, SciPy, Pandas |
| Statistical visualisation | Matplotlib, SVG |
| Database | PostgreSQL, Psycopg |
| Backend | FastAPI, Uvicorn |
| Frontend | HTML, CSS, JavaScript, Jinja2 |
| Research environment | JupyterLab |
| Testing | Pytest, pytest-cov |
| Infrastructure | Docker Compose |
| Automation | GitHub Actions |
| Version control | Git |

## Project Structure

```text
quench-atlas/
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   ├── raw/
│   ├── generate.py
│   └── corrupt.py
├── database/
│   └── schema.sql
├── docs/
├── notebooks/
│   └── 01_magnet_training_analysis.ipynb
├── src/
│   ├── extraction.py
│   ├── transformation.py
│   ├── validation.py
│   ├── database.py
│   ├── pipeline.py
│   ├── analysis.py
│   ├── modelling.py
│   ├── anomalies.py
│   ├── comparison.py
│   ├── services.py
│   ├── app.py
│   ├── templates/
│   └── static/
├── tests/
├── .env.example
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

## Installation

### Prerequisites

- Python 3.14.3
- Docker and Docker Compose
- Git

### 1. Create a virtual environment

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install -r requirements-lock.txt
```

### 3. Configure the environment

```bash
cp .env.example .env
```

Set a local development password in `.env`.

Never commit this file to version control.

### 4. Start PostgreSQL

```bash
docker compose up -d
docker compose ps
```

Wait until PostgreSQL reports a healthy status.

### 5. Generate synthetic data

```bash
python -m data.generate
```

### 6. Execute the ingestion pipeline

```bash
python -m src.pipeline
```

### 7. Launch the application

```bash
python -m uvicorn src.app:app \
  --host 127.0.0.1 \
  --port 8000
```

Dashboard: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs


## Interactive Scientific Dashboard

### Experimental Overview

![Dashboard overview](docs/images/dashboard-overview.png)

### Statistical Anomaly Detection

![Anomaly detection](docs/images/anomaly-detection.png)

### Laboratory Comparison

![Laboratory comparison](docs/images/laboratory-comparison.png)

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Scientific dashboard |
| GET | `/api/health` | Database health check |
| GET | `/api/summary` | Experimental overview |
| GET | `/api/magnets` | Magnet inventory |
| GET | `/api/magnets/{magnet_id}` | Magnet details |
| GET | `/api/models` | Statistical model estimates |
| GET | `/api/anomalies` | Statistical anomalies |
| GET | `/api/comparison` | Laboratory comparison |

## Scientific Notebook

Launch JupyterLab from the project root:

```bash
python -m jupyterlab
```

Open:

`notebooks/01_magnet_training_analysis.ipynb`

Execute all cells sequentially to reproduce the
statistical analysis using the populated database.

## Testing

The project contains 134 collected automated
test cases, including 16 database integration tests.

### Unit tests

```bash
python -m pytest
```

### Integration database setup

For the initial test database setup:

```bash
docker compose exec postgres \
  createdb -U quench_user quench_atlas_test

docker compose exec -T postgres \
  psql -U quench_user \
  -d quench_atlas_test \
  -v ON_ERROR_STOP=1 < database/schema.sql
```

### Full test suite and coverage

```bash
python -m pytest --run-integration \
  --cov=src \
  --cov=data \
  --cov-report=term-missing
```

Integration tests use a dedicated test database
to isolate testing from application data.

## Continuous Integration

The GitHub Actions workflow is configured to:

1. Provision an isolated Linux environment.
2. Install Python dependencies.
3. Initialise PostgreSQL databases.
4. Regenerate synthetic experimental data.
5. Execute unit and integration tests.
6. Generate coverage and test execution reports.

## Shutdown

Stop the application and JupyterLab using Ctrl+C.

Stop PostgreSQL:

```bash
docker compose down
```

The persistent database volume is retained.

## Limitations

- All experimental measurements are synthetic.
- The training model is a simplified representation
  of physical magnet behaviour.
- Statistical conclusions are restricted to the
  simulated experimental conditions.
- Parameter uncertainty is not fully propagated
  through downstream statistical analyses.
- The dashboard is designed for local exploration.
- Authentication and production deployment are
  outside the current project scope.

## Future Development

- Validation using real experimental measurements.
- Hierarchical statistical modelling.
- Bayesian uncertainty quantification.
- Monte Carlo simulation studies.
- Multivariate anomaly detection.
- Prometheus-based application metrics.
- OpenTelemetry instrumentation.
- Automated operational alerting.


## References

- *Retraining of the 1232 Main Dipole Magnets in the LHC*.
  [Publication](https://inspirehep.net/literature/1423499)

- NIST/SEMATECH. *e-Handbook of Statistical Methods:
  Detection of Outliers*.
  [NIST](https://itl.nist.gov/div898/handbook/eda/section3/eda35h.htm)

- Bland, J. M., & Altman, D. G. (1986).
  *Statistical Methods for Assessing Agreement Between
  Two Methods of Clinical Measurement*. The Lancet.
  [DOI](https://doi.org/10.1016/S0140-6736(86)90837-8)

- Virtanen, P., et al. (2020).
  *SciPy 1.0: Fundamental Algorithms for Scientific
  Computing in Python*. Nature Methods, 17, 261–272.
  [DOI](https://doi.org/10.1038/s41592-019-0686-2)

## Author

**Clara Pla Ferré**

Background in Applied Statistics, Cybersecurity
and Spacecraft Operations.

Research interests include scientific computing,
statistical modelling, experimental data analysis,
observability engineering and system reliability.

## Disclaimer

QuenchAtlas is an independent, research-oriented software prototype based entirely on synthetic experimental data.

The software is intended for scientific exploration and methodological demonstration, not for validated magnet qualification or engineering decision-making.
