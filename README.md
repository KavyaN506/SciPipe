# ⚛️ SciPipe
### Scientific Data Processing Pipeline

<p align="center">
  <strong>A modular, reproducible, and containerized pipeline for scientific data processing.</strong>
  <br />
  From CSV and CERN ROOT datasets to validated data, statistical summaries, and persistent execution metadata.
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
  <a href="#overview">Overview</a> •
  <a href="#features">Features</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#cloud-execution">Cloud Execution</a> •
  <a href="#testing--ci">Testing</a>
</p>

---

## 🔬 Overview

Scientific datasets are often heterogeneous and require consistent processing, validation, and traceability. Reliable scientific workflows need more than file ingestion: they need reproducible transformations, data-quality checks, statistical analysis, and structured execution records.

**SciPipe** is a Python-based scientific data processing system designed around these requirements.

It integrates:

- CSV and CERN ROOT data ingestion
- Configurable data-quality validation
- Modular transformations and filtering
- Descriptive statistical analysis
- JSON validation and execution reports
- PostgreSQL-backed metadata persistence
- Version-controlled database migrations
- Docker-based reproducible execution
- Automated testing and cloud execution through GitHub Actions

The project explores software engineering practices relevant to scientific computing: modularity, reproducibility, data integrity, automation, and maintainability.

## ✨ Features

### 📂 Multi-format ingestion
- CSV datasets using pandas
- ROOT files using Uproot
- Awkward Array integration
- Configurable ROOT trees and branches

### 🛡️ Data quality validation
- Required-column checks
- Missing-value detection
- Numeric type validation
- Unique identifier checks
- Value and range constraints
- IQR-based outlier detection

### ⚙️ Data processing
- Addition, subtraction, multiplication, and division
- Minimum-value filtering
- Range-based filtering
- Processed dataset generation

### 📊 Statistical analysis
- Event and record counts
- Mean and standard deviation
- Minimum and maximum values
- Column-level statistical summaries
- Numeric-variable histograms
- Pearson correlation heatmap

### 🗄️ Persistent storage
- PostgreSQL integration
- SQLAlchemy data models and repositories
- Pipeline execution records
- Validation results
- Column-level statistics
- Alembic database migrations

### 🐳 Reproducible execution
- Production Docker image
- Dedicated Docker testing image
- Docker Compose orchestration
- Structured logging
- GitHub Actions continuous integration
- On-demand cloud pipeline execution

## 🏗️ Architecture

SciPipe follows a modular pipeline architecture. YAML configuration controls ingestion and validation, while independent modules handle processing, analysis, reporting, and persistence.

```mermaid
flowchart TD
    A["CSV Dataset"] --> C["Data Ingestion"]
    B["CERN ROOT Dataset"] --> C
    Y["YAML Configuration"] --> C
    C --> D["Schema Validation"]
    D --> E["Data Processing"]
    E --> F["Statistical Analysis"]
    D --> G["JSON Validation Report"]
    E --> H["Processed Dataset"]
    F --> I["Column Statistics"]
    C --> J["Execution Metadata"]
    G --> K[("PostgreSQL")]
    I --> K
    J --> K
```

### Pipeline lifecycle

| Stage | Responsibility |
|---|---|
| 01 — Configuration | Load YAML pipeline settings |
| 02 — Ingestion | Read CSV or ROOT datasets |
| 03 — Validation | Evaluate data-quality rules |
| 04 — Processing | Transform and filter data |
| 05 — Analysis | Calculate descriptive statistics and generate plots |
| 06 — Reporting | Generate validation, analysis, and execution reports |
| 07 — Persistence | Store execution and analysis information in PostgreSQL |

## 🧰 Technology Stack

| Component | Purpose |
|---|---|
| Python | Core application |
| pandas / NumPy | Data manipulation and numerical operations |
| Uproot / Awkward Array | ROOT file ingestion |
| PyYAML | Configuration management |
| Matplotlib | Scientific visualizations |
| PostgreSQL | Persistent metadata and summaries |
| SQLAlchemy / Psycopg | Database integration |
| Alembic | Version-controlled schema migrations |
| pytest | Automated testing |
| Docker / Compose | Containerization and orchestration |
| GitHub Actions | Continuous integration and cloud execution |
| Neon | Managed PostgreSQL database |

## 📁 Project Structure

```text
SciPipe/
├── .github/
│   └── workflows/
│       ├── tests.yml
│       └── cloud-run.yml
├── configs/
│   ├── pipeline.yaml
│   ├── root_pipeline.yaml
│   ├── postgres_pipeline.yaml
│   └── root_postgres_pipeline.yaml
├── data/
│   ├── sample/
│   └── processed/
├── migrations/
│   └── versions/
├── scripts/
│   └── create_sample_root.py
├── src/scipipe/
│   ├── analysis/
│   ├── database/
│   ├── ingestion/
│   ├── processing/
│   ├── reporting/
│   ├── validation/
│   ├── cli.py
│   ├── config.py
│   ├── logging_config.py
│   └── pipeline.py
├── tests/
├── Dockerfile
├── compose.yaml
├── alembic.ini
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

SciPipe can persist pipeline execution records, validation results, and column-level statistics in PostgreSQL.

Create a local environment file:

```bash
cp .env.example .env
```

Configure a strong local database password and the appropriate connection settings in `.env`. Never commit `.env` or expose database credentials.

Run the PostgreSQL-enabled pipeline:

```bash
python -m scipipe.cli run --config configs/root_postgres_pipeline.yaml
```

For standalone execution, PostgreSQL must be available and `DATABASE_URL` must be configured in the environment.

## 🧱 Database Schema Migrations

SciPipe uses Alembic to manage version-controlled database schema changes.

The initial migration creates:

- `pipeline_runs`
- `validation_results`
- `column_statistics`

The `alembic_version` table tracks the applied migration revision.

Database migrations are applied automatically during pipeline database initialization, before execution results are persisted.

Migration files are maintained in:

```text
migrations/
└── versions/
```

## ☁️ Cloud Execution

SciPipe supports on-demand cloud execution through **GitHub Actions**, using a production Docker image and a managed Neon PostgreSQL database.

### Execution workflow

1. A workflow is manually triggered through GitHub Actions.
2. The repository is checked out.
3. The production Docker image is built.
4. The pipeline runs inside the container.
5. SciPipe connects to Neon PostgreSQL using the `DATABASE_URL` repository secret.
6. Alembic applies database migrations when required.
7. Execution metadata, validation results, and column statistics are persisted in PostgreSQL.

### Cloud architecture

```mermaid
flowchart TD
    A["GitHub Actions<br/>Manual Trigger"] --> B["Checkout Repository"]
    B --> C["Build Production Docker Image"]
    C --> D["Execute SciPipe CLI"]
    D --> E["ROOT Data Ingestion"]
    E --> F["Validation and Processing"]
    F --> G["Statistical Analysis"]
    D --> H["Alembic Migrations"]
    H --> I[("Neon PostgreSQL")]
    G --> I
```

### Cloud configuration

The workflow is located at:

```text
.github/workflows/cloud-run.yml
```

Configure a GitHub Actions repository secret named:

```text
DATABASE_URL
```

Use the PostgreSQL connection string supplied by Neon. Keep credentials in GitHub Secrets rather than committing them to the repository.

To execute the cloud pipeline:

1. Open the repository's **Actions** tab.
2. Select **Run SciPipe in the Cloud**.
3. Click **Run workflow** and select the `main` branch.
4. Inspect the execution logs and final pipeline summary.

### Verified cloud execution

The cloud workflow was successfully executed using GitHub Actions and a production Docker container, with persistent records verified in Neon PostgreSQL.

| Metric | Verified result |
|---|---|
| Input format | ROOT |
| ROOT tree | `Events` |
| Input records | 5 |
| Input columns | 4 |
| Output records | 5 |
| Output columns | 4 |
| Validation | Passed |
| Rows removed | 0 |
| Database persistence | Successful |
| Database migration | Applied successfully |

**Verified cloud execution record:**

```text
Run ID:
71c9bb22-befc-42a6-a288-80eef537fe57

Status: success
Database: Neon PostgreSQL
```

The following database tables were verified in the Neon `public` schema:

- `pipeline_runs`
- `validation_results`
- `column_statistics`
- `alembic_version`

The cloud workflow is an on-demand execution environment, not a continuously running web service. Pipeline files and reports generated inside the temporary container are not automatically retained as downloadable artifacts unless artifact upload is configured.

**[View GitHub Actions execution history →](https://github.com/KavyaN506/SciPipe/actions)**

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

The project has a verified suite of **70 passing tests**, covering:

- CSV and ROOT ingestion
- Schema validation
- Scientific transformations
- Statistical analysis
- Visualization generation
- JSON reporting
- PostgreSQL persistence
- CLI behavior
- End-to-end pipeline execution

GitHub Actions automatically runs tests on pushes to `main` and pull requests targeting `main`.

**[View CI workflow and execution history →](https://github.com/KavyaN506/SciPipe/actions)**

## ⚠️ Current Scope & Limitations

- The end-to-end processing workflow currently operates on tabular data.
- ROOT ingestion supports configurable trees and branches, but arbitrary jagged event structures are not yet supported throughout the tabular pipeline.
- The sample configurations and datasets demonstrate the workflow; they are not a complete experiment-specific physics analysis framework.
- Statistical summaries are descriptive, not a substitute for domain-specific scientific inference.
- PostgreSQL persistence requires a correctly configured database connection.
- Cloud execution currently uses an on-demand GitHub Actions workflow rather than a continuously hosted service.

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

The project aims to develop a reproducible and extensible foundation for scientific data workflows while applying engineering practices such as modular architecture, automated testing, containerization, structured logging, database migrations, and persistent metadata.

It is being developed with an interest in scientific software, particle physics data workflows, and data-intensive research environments.

---

<p align="center">
  <strong>Built with Python, scientific computing tools, and a passion for reproducible research. ⚛️</strong>
  <br /><br />
  <sub>Developed by Kavya Nair</sub>
  <br /><br />
  <a href="https://github.com/KavyaN506/SciPipe">GitHub Repository</a> •
  <a href="https://github.com/KavyaN506/SciPipe/actions">GitHub Actions</a>
</p>
