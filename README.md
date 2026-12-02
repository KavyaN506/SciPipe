# ⚛️ SciPipe
### Scientific Data Processing Pipeline

<p align="center">
  <strong>A modular, reproducible, and containerized pipeline for scientific data processing.</strong>
  <br />
  From raw CSV and CERN ROOT datasets to validated data, statistical summaries, and persistent metadata.
</p>

<p align="center">
  <a href="https://github.com/KavyaN506/SciPipe/actions/workflows/tests.yml">
    <img src="https://github.com/KavyaN506/SciPipe/actions/workflows/tests.yml/badge.svg" alt="CI Status" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/ROOT-Data%20Support-6C3483" alt="ROOT Support" />
  <img src="https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/PostgreSQL-Integrated-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Tests-70%20passing-success?logo=pytest&logoColor=white" alt="Tests" />
</p>

<p align="center">
  <a href="#-overview">Overview</a> •
  <a href="#-features">Features</a> •
  <a href="#-architecture">Architecture</a> •
  <a href="#-quick-start">Quick Start</a> •
  <a href="#-testing--ci">Testing</a> •
  <a href="#-roadmap">Roadmap</a>
</p>

---

## 🔬 Overview

Scientific datasets are often large, heterogeneous, and difficult to process consistently. Reliable analysis requires more than reading a file: it requires validation, reproducible transformations, statistical analysis, traceable execution, and structured storage.

**SciPipe** is a Python-based scientific data processing system built to address these workflow requirements.

It brings together:

- CSV and CERN ROOT data ingestion
- Configurable scientific data-quality validation
- Modular data transformations
- Descriptive statistical analysis
- JSON validation reports and execution metadata
- PostgreSQL-backed persistence
- Docker-based reproducible execution
- Automated testing and continuous integration

The project focuses on software engineering principles used in scientific computing: modularity, reproducibility, data integrity, automation, and maintainability.

## ✨ Features

<table>
<tr>
<td width="50%">

### 📂 Multi-format ingestion
- CSV datasets using pandas
- ROOT files using Uproot
- Awkward Array integration
- Configurable ROOT trees and branches

</td>
<td width="50%">

### 🛡️ Data quality validation
- Required-column checks
- Missing-value detection
- Numeric type validation
- Unique identifier checks
- Value and range constraints
- IQR-based outlier detection

</td>
</tr>
<tr>
<td width="50%">

### ⚙️ Data processing
- Addition and subtraction
- Multiplication and division
- Minimum-value filtering
- Range-based filtering
- Processed dataset output

</td>
<td width="50%">

### 📊 Statistical analysis
- Event and record counts
- Mean and standard deviation
- Minimum and maximum values
- Column-level statistical summaries
- Numeric-variable histograms
- Pearson correlation heatmap

</td>
</tr>
<tr>
<td width="50%">

### 🗄️ Persistent storage
- PostgreSQL integration
- SQLAlchemy data models
- Pipeline execution records
- Validation results
- Column statistics

</td>
<td width="50%">

### 🐳 Reproducible execution
- Docker production image
- Dedicated Docker test image
- Docker Compose orchestration
- Structured logging
- GitHub Actions CI

</td>
</tr>
</table>

## 🏗️ Architecture

SciPipe follows a modular pipeline architecture. Configuration controls ingestion and validation, while independent modules handle processing, analysis, reporting, and persistence.

```mermaid
flowchart TD
    A["📄 CSV Dataset"] --> C["Data Ingestion"]
    B["⚛️ CERN ROOT Dataset"] --> C

    Y["YAML Configuration"] --> C
    Y --> D["Schema Validation"]

    C --> D
    D --> E["Data Processing"]
    E --> F["Statistical Analysis"]

    D --> G["JSON Validation Report"]
    E --> H["Processed Dataset"]
    F --> I["Column Statistics"]

    C --> J["Execution Metadata"]

    G --> K[("PostgreSQL")]
    I --> K
    J --> K

    style A fill:#dbeafe,stroke:#2563eb,color:#172554
    style B fill:#ede9fe,stroke:#7c3aed,color:#2e1065
    style K fill:#d1fae5,stroke:#059669,color:#064e3b
```

### Pipeline lifecycle

| Stage | Responsibility |
|---|---|
| 01 — Configuration | Load YAML pipeline settings |
| 02 — Ingestion | Read CSV or ROOT datasets |
| 03 — Validation | Evaluate data quality rules |
| 04 — Processing | Transform and filter data |
| 05 — Analysis | Calculate descriptive statistics and generate scientific plots |
| 06 — Reporting | Generate validation, analysis, and execution metadata reports |
| 07 — Persistence | Store execution and analysis information in PostgreSQL |

## 🧰 Technology Stack

<p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white" />
  <img src="https://img.shields.io/badge/ROOT%20%7C%20Uproot-6C3483?style=for-the-badge" />
  <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" />
  <img src="https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" />
</p>

| Component | Purpose |
|---|---|
| Python | Core application |
| pandas / NumPy | Data manipulation and numerical operations |
| Uproot / Awkward Array | ROOT file ingestion |
| PyYAML | Configuration management |
| PostgreSQL | Persistent metadata and summaries |
| SQLAlchemy / Psycopg | Database integration |
| pytest | Automated testing |
| Docker / Compose | Containerization and orchestration |
| GitHub Actions | Continuous integration |
| Alembic | Version-controlled database schema migrations |

## 📁 Project Structure

```text
SciPipe/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── configs/
│   ├── pipeline.yaml
│   ├── root_pipeline.yaml
│   ├── postgres_pipeline.yaml
│   └── root_postgres_pipeline.yaml
│
├── data/
│   ├── sample/
│   └── processed/
│
├── scripts/
│   └── create_sample_root.py
│
├── src/scipipe/
│   ├── analysis/
│   │   └── statistics.py
│   │   └── visualization.py
│   ├── database/
│   │   ├── database.py
│   │   ├── models.py
│   │   └── repository.py
│   ├── ingestion/
│   │   ├── csv_reader.py
│   │   └── root_reader.py
│   ├── processing/
│   │   └── transforms.py
│   ├── reporting/
│   │   ├── json_report.py
│   │   ├── analysis_report.py
│   │   └── run_metadata.py
│   ├── validation/
│   │   └── schema.py
│   ├── cli.py
│   ├── config.py
│   ├── logging_config.py
│   └── pipeline.py
│
├── tests/
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Git
- pip
- Docker and Docker Compose (for containerized execution)

### 1. Clone the repository

```bash
git clone https://github.com/KavyaN506/SciPipe.git
cd SciPipe
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

### 4. Run a CSV pipeline

```bash
python -m scipipe.cli run --config configs/pipeline.yaml
```

### 5. Run a ROOT pipeline

```bash
python -m scipipe.cli run --config configs/root_pipeline.yaml
```

The sample ROOT configuration reads the `Events` tree and selected scalar branches from `data/sample/sample.root`.

To regenerate the sample ROOT dataset:

```bash
python scripts/create_sample_root.py
```

### CLI usage

```bash
python -m scipipe.cli --help
python -m scipipe.cli run --help
```

## 🗄️ PostgreSQL Integration

SciPipe can persist execution records, validation results, and column-level statistics in PostgreSQL.

Create a local environment file:

```bash
cp .env.example .env
```

Set a strong local database password in `.env`. Never commit this file or expose its credentials.

Run the PostgreSQL-enabled pipeline:

```bash
python -m scipipe.cli run --config configs/root_postgres_pipeline.yaml
```

For the standalone command, ensure PostgreSQL is running and `DATABASE_URL` is available in your environment.


## 🗄️ Database Schema Migrations

SciPipe uses Alembic to manage version-controlled database schema changes.

The initial migration creates the following tables:

- `pipeline_runs`
- `validation_results`
- `column_statistics`

### Migration workflow

Database migrations are applied automatically when the SciPipe pipeline initializes its database connection. This keeps the database schema synchronized with the version of the application being executed.

For a new deployment:

1. Copy `.env.example` to `.env`.
2. Configure the PostgreSQL connection settings in `.env`.
3. Start the application using the Docker Compose instructions below.
4. SciPipe applies the migrations before persisting pipeline execution results.

Migration files are maintained in `migrations/versions/`.


## 🐳 Docker Deployment

Docker Compose runs the application and PostgreSQL together.

```bash
docker compose up --build
```

The Compose configuration:

1. Starts PostgreSQL 17.
2. Waits for the database health check.
3. Starts the SciPipe production container.
4. Executes the configured ROOT-to-PostgreSQL pipeline.

Useful commands:

```bash
# View container status
docker compose ps -a

# View application logs
docker compose logs scipipe

# Stop services
docker compose down
```

The PostgreSQL named volume preserves database data when containers are stopped normally. Use `docker compose down -v` only when you intend to delete that volume and its data.

### Dedicated testing image

```bash
docker build --target test -t scipipe-test .
docker run --rm scipipe-test
```

The production image excludes development-only dependencies such as pytest.

## 🧪 Testing & CI

SciPipe uses pytest for automated testing.

Run tests locally:

```bash
python -m pytest tests/ -v
```

<p align="center">
  <img src="https://img.shields.io/badge/Automated%20Tests-70%20Passing-2ea44f?style=for-the-badge&logo=pytest&logoColor=white" />
  <img src="https://img.shields.io/badge/Docker%20Testing-Passing-2496ED?style=for-the-badge&logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/GitHub%20Actions-Success-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" />
</p>

The 70-test suite covers CSV and ROOT ingestion, schema validation, scientific transformations, statistical analysis, visualization generation, JSON reporting, PostgreSQL persistence, CLI behavior, and end-to-end pipeline execution.

GitHub Actions automatically runs tests on pushes to `main` and pull requests targeting `main`.

**[View CI workflow and execution history →](https://github.com/KavyaN506/SciPipe/actions)**

## ⚠️ Current Scope & Limitations

- The end-to-end processing workflow currently operates on tabular data.
- ROOT ingestion supports configurable trees and branches, but arbitrary jagged event structures are not yet supported throughout the tabular pipeline.
- The sample configurations and datasets demonstrate the workflow; they are not a complete experiment-specific physics analysis framework.
- Statistical summaries are descriptive, not a substitute for domain-specific scientific inference.
- PostgreSQL persistence requires a correctly configured database connection.

## 🧭 Roadmap

The following are planned extensions, not currently implemented features.

- [ ] End-to-end support for jagged ROOT event data
- [ ] Additional scientific data formats
- [ ] More advanced data-quality metrics
- [ ] Performance benchmarking on larger datasets
- [ ] Expanded integration and stress testing
- [ ] Enhanced execution monitoring and observability
- [ ] Extended scientific analysis workflows

## 🎯 Project Motivation

SciPipe is a practical exploration of the intersection of **scientific computing and software engineering**.

The project aims to develop a reproducible and extensible foundation for scientific data workflows while applying engineering practices such as modular architecture, automated testing, containerization, structured logging, and persistent metadata.

It is being developed with an interest in scientific software and data-intensive research environments.

---

<p align="center">
  <strong>Built with Python, scientific computing tools, and a passion for reproducible research. ⚛️</strong>
  <br />
  <sub>Developed by Kavya Nair</sub>
  <br /><br />
  <a href="https://github.com/KavyaN506/SciPipe">GitHub Repository</a> •
  <a href="https://github.com/KavyaN506/SciPipe/actions">CI Pipeline</a>
</p>
