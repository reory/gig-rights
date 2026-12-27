# 📒👨🏽‍⚖️ Gig-Rights

![Python Version](https://img.shields.io/badge/python-3.14-blue)
![Last Commit](https://img.shields.io/github/last-commit/reory/gig-rights?cacheSeconds=60)
![Repo Size](https://img.shields.io/github/repo-size/reory/gig-rights?cacheSeconds=60)
![License](https://img.shields.io/badge/License-MIT-green)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red.svg)](https://www.sqlalchemy.org/)
![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)
[![Typer](https://img.shields.io/badge/CLI-Typer-009485?style=flat-square&logo=python&logoColor=white)](https://typer.tiangolo.com/)

**Gig-Rights** is a Python-based UK statutory holiday entitlement calculation and audit engine.

It provides worker classification, holiday entitlement calculations, historical pay analysis, persistent audit records, a REST API, command-line tools and downloadable PDF reports.

Built with **Python 3.14, FastAPI, Pydantic, SQLAlchemy, SQLite, Typer and ReportLab**, Gig-Rights is designed around separation of concerns, decimal-based financial calculations and traceable calculation records.

---

## 📑 Table of Contents

- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [Key Features](#-key-features)
- [Technology Stack](#-technology-stack)
- [Project Architecture](#-project-architecture)
- [Project Structure](#-project-directory-structure)
- [Requirements](#️-requirements)
- [Installation and Setup](#️-installation-and-setup)
- [Makefile Commands](#-makefile-commands)
- [Command-Line Interface](#-command-line-interface)
- [REST API](#-rest-api)
- [Testing and Coverage](#-testing-and-coverage)
- [Known Limitations](#-known-limitations)
- [Roadmap Features](#️-roadmap-features)

---

## 🕵️ The Problem

UK statutory holiday calculations are complex, particularly for irregular-hours and part-year workers. Accurate worker classification, entitlement calculations and historical pay records are essential, while traditional spreadsheet workflows can introduce errors and make compliance auditing difficult.

---

## ✅ The Solution

Gig-Rights provides a modular Python engine for worker classification, statutory holiday calculations and auditable record-keeping. Combining FastAPI, Typer, SQLite and PDF reporting, it delivers transparent, reproducible calculations through a maintainable and testable architecture.

---

## 🚀 Key Features

<details>
    <summary>click here</summary>

### 👷 Worker Classification

Gig-Rights supports three worker categories:

| Classification | Internal value |
|---|---|
| Regular fixed-hours worker | `regular_fixed` |
| Irregular-hours worker | `irregular_hours` |
| Part-year worker | `part_year` |

The classification engine evaluates:

- Whether contractual paid hours vary.
- Whether a fixed rotating pattern exists.
- Whether unpaid non-working weeks occur during the leave year.

The result includes:

- Worker classification.
- Eligibility for the implemented 12.07% accrual method.
- Rolled-up holiday pay eligibility.
- Classification rationale.
- Compliance warnings where applicable.

Classification is decision support. Contractual and legal circumstances must be reviewed independently.

### 🧮 Calculation Strategies

The engine currently implements:

1. **12.07% holiday entitlement accrual**
2. **12.07% rolled-up holiday pay**
3. **52-week historical reference-period calculation**

Calculations use Python's `Decimal` type to avoid ordinary binary floating-point arithmetic in the core calculation logic.

### 🗄️ Persistent Audit Records

Each successfully recorded calculation produces an audit entry containing:

- Worker identifier.
- Calculation method.
- Pay-period dates.
- Hours worked.
- Gross pay.
- Calculated entitlement hours.
- Holiday pay due.
- Calculation metadata.
- Audit identifier.
- Creation timestamp.

### 🔐 Audit Integrity

The SQLite implementation includes:

- Append-only audit recording.
- Database triggers rejecting ordinary audit updates and deletions.
- Repository transaction handling.
- Decimal-safe value persistence.
- Worker profile consistency checks.

These mechanisms improve audit integrity but do not provide absolute tamper-proof storage.

</details>

---

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14 | Application language |
| FastAPI | REST API |
| Pydantic v2 | Data models and validation |
| SQLAlchemy | ORM and database access |
| SQLite | Persistent data storage |
| Typer | Command-line interface |
| Rich | CLI output formatting |
| Loguru | Application logging |
| ReportLab | PDF generation |
| Pytest | Automated testing |
| Hypothesis | Property-based testing |
| Ruff | Linting and formatting |
| uv | Python dependency management |
| Docker | Containerised execution |
| Docker Compose | Container orchestration |
| Make | Development command shortcuts |

---

## 🏗️ Project Architecture

<details>
    <summary>click here</summary>

Gig-Rights separates application interfaces, calculation logic and persistence.

```plaintext
                 REST API / CLI
                       |
                       v
              Pydantic Validation
                       |
                       v
               Domain Models
                       |
                       v
              Calculation Engine
                       |
                       v
               Audit Repository
                       |
                       v
                  SQLite
                       |
                       v
               Audit Records
                       |
                       v
                PDF Reporting
```

The core calculators do not require direct database access.

Calculation results are returned as domain objects before being passed to the repository for persistence.

This separation supports independent testing and future database or interface changes.

</details>
---

## 📁 Project Structure

<details>
    <summary>click here</summary>

```plaintext
gig-rights/
|
├── gig_rights/
│   |
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   └── schemas.py
│   |
│   ├── cli/
│   │   ├── __init__.py
│   │   └── main.py
│   |
│   ├── core/
│   │   ├── calculators/
│   │   │   ├── __init__.py
│   │   │   ├── accrual.py
│   │   │   ├── base.py
│   │   │   ├── reference_period.py
│   │   │   └── rolled_up.py
│   │   |
│   │   ├── __init__.py
│   │   ├── classification.py
│   │   └── models.py
│   |
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── repository.py
│   │   ├── session.py
│   │   └── types.py
│   |
│   ├── reports/
│   │   ├── __init__.py
│   │   └── pdf_generator.py
│   |
│   ├── __init__.py
│   └── main.py
|
├── data/
│   └── test_pay_periods.csv
|
├── tests/
│   ├── __init__.py
│   ├── test_accrual_calculator.py
│   ├── test_audit_integrity.py
│   ├── test_classification.py
│   ├── test_cli.py
│   ├── test_main.py
│   ├── test_models.py
│   ├── test_pdf_generator.py
│   ├── test_reference_period_calculator.py
│   ├── test_regressions.py
│   ├── test_repository.py
│   ├── test_rolled_up_calculator.py
│   ├── test_routes.py
│   └── test_session.py
|
├── .python-version
├── CONTRIBUTING.md
├── docker-compose.yml
├── Dockerfile
├── LICENSE.md
├── Makefile
├── pyproject.toml
└── README.md
```

</details>

---

## ⚙️ Requirements

### Local Development

- Python 3.14 or later, subject to dependency compatibility.
- uv.
- Make, if using Makefile shortcuts.
- Git.

### Docker Development

- Docker Desktop or Docker Engine.
- Docker Compose.
- Make, if using Makefile shortcuts.

On Windows, ensure Docker Desktop is running with the Linux container engine enabled.

---

## 🛠️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/reory/gig-rights.git
cd gig-rights
```

#### 3. Quick Start: CLI Commands

Gig-Rights provides a command-line interface for worker classification,
holiday calculations, batch processing and audit exports.

**Display available commands:**

```powershell
uv run gig-rights --help
```

**Classify a worker:**

```powershell
uv run gig-rights classify --hours 0 --unpaid-weeks
```

**Calculate holiday entitlement:**

```powershell
uv run gig-rights calculate --worker-id W-001 --name "Example Worker" --type irregular_hours --method 12.07_percent_accrual --hours 37.5 --pay 750.00 --start 2026-07-01 --end 2026-07-07
```

**Process batch calculations:**

```powershell
uv run gig-rights batch-csv data/test_pay_periods.csv
```

**Export audit records to CSV:**

```powershell
uv run gig-rights export-audit W-001 --format csv
```

**Export audit records to Excel:**

```powershell
uv run gig-rights export-audit W-001 --format excel
```

**Specify a custom export filename:**

```powershell
uv run gig-rights export-audit W-001 --format excel --output audit.xlsx
```

Audit exports preserve recorded calculation values and metadata without
modifying existing database records.

Use `--help` with any command to view its available options.

### 2. Install Dependencies

The project uses `uv` for local dependency management.

```bash
uv sync
```

Alternatively:

```bash
make install
```

The project's `.python-version` specifies Python 3.14.

### 3. Run the API Locally

```bash
make run
```

Equivalent command:

```bash
uv run uvicorn gig_rights.main:app --reload
```

The API is available at:

- [API documentation](http://127.0.0.1:8000/docs)
- [Health endpoint](http://127.0.0.1:8000/health)

### 4. Run with Docker

Start Docker Desktop or Docker Engine.

Then run:

```bash
make build
```

This builds the image and starts the API service.

Check the container:

```bash
docker compose ps
```

View logs:

```bash
make logs
```

Stop the service:

```bash
make down
```

The `down` command does not remove the named database volume.

---

## ⚡ Makefile Commands

<details>
    <summary>click here</summary>

The Makefile provides shortcuts for development and container operations.

### Local Development

| Command | Description |
|---|---|
| `make help` | Display available commands |
| `make install` | Synchronise development dependencies |
| `make lock` | Update the uv dependency lockfile |
| `make run` | Start the local FastAPI development server |
| `make test` | Run the Pytest suite |
| `make lint` | Run Ruff lint checks |
| `make format` | Format Python source files |
| `make format-check` | Check Python formatting |
| `make check` | Run lint, formatting and tests |
| `make clean` | Remove Python caches and test artifacts |

### Docker Commands

| Command | Description |
|---|---|
| `make up` | Start the API container |
| `make build` | Rebuild and start the API container |
| `make down` | Stop and remove the Compose containers |
| `make restart` | Restart the API service |
| `make logs` | Follow API logs |
| `make test-docker` | Run tests inside a temporary container |
| `make cli-batch` | Process the sample CSV using Docker |
| `make cli-classify` | Run an example worker classification |

Run:

```bash
make help
```

to display the commands directly in your terminal.

</details>

---

## 💻 Command-Line Interface

<details>
    <summary>click here</summary>

Gig-Rights exposes a Typer application named:

```text
gig-rights
```

When using `uv`, commands can be executed with:

```bash
uv run gig-rights
```

### Classify a Worker

```bash
uv run gig-rights classify --hours 0 --unpaid-weeks
```

Other classification options include:

```text
--hours
--fixed-pattern
--unpaid-weeks
```

The command displays the classification result and supporting rationale.

### Calculate Holiday Accrual

```bash
uv run gig-rights calculate \
  --worker-id W-DEMO-001 \
  --name "Demo Worker" \
  --type irregular_hours \
  --method 12.07_percent_accrual \
  --hours 37.5 \
  --pay 750.00 \
  --start 2026-07-01 \
  --end 2026-07-07
```

The example above uses Bash-style line continuation.

For PowerShell, run the command on one line:

```powershell
uv run gig-rights calculate --worker-id W-DEMO-001 --name "Demo Worker" --type irregular_hours --method 12.07_percent_accrual --hours 37.5 --pay 750.00 --start 2026-07-01 --end 2026-07-07
```

### Calculate Rolled-Up Holiday Pay

```powershell
uv run gig-rights calculate --worker-id W-DEMO-002 --name "Rolled Up Demo" --type irregular_hours --method rolled_up_pay --hours 37.5 --pay 750.00 --start 2026-07-01 --end 2026-07-07
```

The rolled-up strategy rejects workers classified as `regular_fixed`.

### CLI Calculation Limitations

The individual CLI calculation command supports:

- `12.07_percent_accrual`
- `rolled_up_pay`

The `52_week_reference_period` calculation is available through the REST API.

Unsupported CLI calculation methods return a nonzero exit code.

### Batch CSV Processing

Process the sample dataset locally:

```bash
uv run gig-rights batch-csv data/test_pay_periods.csv
```

Or use Docker:

```bash
make cli-batch
```

The batch command currently uses the 12.07% accrual strategy.

### CSV Format

The required columns are:

```csv
worker_id,worker_name,worker_type,start_date,end_date,hours_worked,gross_pay
```

Example:

```csv
W-001,Alice Smith,irregular_hours,2026-07-01,2026-07-07,37.5,750.00
W-002,Bob Jones,part_year,2026-07-01,2026-07-07,20.0,300.00
```

The sample dataset contains 50 worker records.

**Important:** Batch processing creates audit entries. Reprocessing the same dataset can append additional records.

The batch importer does not currently provide duplicate-import protection.

</details>

---

## 🌐 REST API

<details>
    <summary>click here</summary>

The API is implemented with FastAPI.

Interactive documentation is available at:

[Swagger UI](http://127.0.0.1:8000/docs)

### Available Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Application health check |
| POST | `/api/v1/classify` | Worker classification |
| POST | `/api/v1/calculate` | Holiday calculation and audit recording |
| GET | `/api/v1/audit/{worker_id}` | Worker audit history |
| GET | `/api/v1/reports/{worker_id}/pdf` | Download PDF statement |

### Health Check

Request:

```http
GET /health
```

Expected response:

```json
{
  "status": "ok",
  "service": "GigRights API"
}
```

### Worker Classification

Request:

```http
POST /api/v1/classify
```

Example payload:

```json
{
  "hours_vary_by_contractor": true,
  "fixed_rotation_pattern": false,
  "unpaid_weeks_in_leave_year": false
}
```

The response contains the worker classification, eligibility indicators, rationale and any compliance warning.

### Holiday Calculation

Request:

```http
POST /api/v1/calculate
```

Example payload:

```json
{
  "worker_id": "WORKER-API-001",
  "worker_name": "Example Worker",
  "worker_type": "irregular_hours",
  "leave_year_start": "2026-01-01",
  "method": "12.07_percent_accrual",
  "current_period": {
    "start_date": "2026-07-01",
    "end_date": "2026-07-07",
    "hours_worked": 37.5,
    "gross_pay": 750.00
  },
  "requested_leave_hours": 0,
  "historical_periods": []
}
```

The endpoint calculates the result and records it in the audit database.

### Audit History

Request:

```http
GET /api/v1/audit/W-001
```

The response contains a list of recorded calculations for the worker.

An audit entry includes:

```json
{
  "worker_id": "W-001",
  "method_used": "12.07_percent_accrual",
  "pay_period_start": "2026-07-01",
  "pay_period_end": "2026-07-07",
  "hours_worked": "37.5",
  "gross_pay": "750.00",
  "entitlement_hours": "4.53",
  "holiday_pay_due": "0.00"
}
```

The actual response also contains the audit ID, creation timestamp and metadata.

Decimal values are represented as JSON strings to preserve their decimal representation.

### PDF Report

Request:

```http
GET /api/v1/reports/W-001/pdf
```

The endpoint returns a downloadable PDF statement based on the worker's latest audit entry.

If no audit records exist for the worker, the endpoint returns HTTP 404.

</details>

---

## 🧮 Calculation Strategies

<details>
    <summary>click here</summary>

### 1. Statutory Accrual

Internal method:

```text
12.07_percent_accrual
```

The implemented calculation is:

```text
Accrued Hours = Hours Worked × 0.1207
```

Example:

```text
37.5 × 0.1207 = 4.52625
```

Rounded to two decimal places:

```text
4.53 hours
```

The accrual strategy records:

```text
holiday_pay_due = 0.00
```

Holiday pay is not issued as a rolled-up uplift under this strategy.

### 2. Rolled-Up Holiday Pay

Internal method:

```text
rolled_up_pay
```

The implemented calculation is:

```text
Holiday Pay Uplift = Gross Pay × 0.1207
```

Example:

```text
£750.00 × 0.1207 = £90.525
```

Rounded to two decimal places:

```text
£90.53
```

The calculator also returns entitlement hours.

The strategy rejects workers classified as `regular_fixed`.

### 3. Reference-Period Calculation

Internal method:

```text
52_week_reference_period
```

The calculator derives an hourly rate from historical earnings and recorded hours.

The intended processing includes:

- Historical period validation.
- Chronological ordering.
- Exclusion of zero-pay periods.
- Selection of up to 52 eligible paid weeks.
- A maximum 104-week lookback.
- Duplicate and overlapping period checks.
- Decimal-based calculation.

The calculated hourly rate is multiplied by the requested leave hours.

**Important:** The implementation expects weekly historical records. The legal treatment of different pay frequencies, statutory weeks, leave dates and special payment circumstances requires further validation.

</details>

---

## 🗄️ Database and Audit Integrity

<details>
    <summary>click here</summary>

Gig-Rights uses SQLite with SQLAlchemy.

### Database Tables

The principal tables are:

```text
workers
audit_logs
```

### Local Database

When running locally, the default database URL is:

```text
sqlite:///./gig_rights.db
```

This creates the SQLite file relative to the application's working directory.

### Docker Database

Docker Compose configures:

```text
sqlite:////app/data/db/gig_rights.db
```

The database directory is backed by a named Docker volume:

```text
gig_data
```

This allows database records to survive ordinary container restarts and recreation.

### Database Configuration

The application reads the database connection string from:

```text
DATABASE_URL
```

When the variable is not supplied, the local SQLite default is used.

### Decimal-Safe Persistence

The application uses a custom SQLAlchemy type:

```python
DecimalString
```

Defined in:

```text
gig_rights/db/types.py
```

It converts Decimal values into strings for storage and restores them as Decimal objects when retrieved.

Example:

```text
Decimal("90.53")
       |
       v
     "90.53"
       |
       v
Decimal("90.53")
```

This avoids intentionally converting financial values to binary floating-point numbers during database persistence.

### Append-Only Audit Records

The audit model includes SQLite triggers that reject ordinary:

```sql
UPDATE audit_logs
```

and:

```sql
DELETE FROM audit_logs
```

operations.

The repository also provides transaction handling and rollback support.

### Audit Integrity Limitations

The audit database is not cryptographically tamper-proof.

Database administrators or users with sufficient filesystem permissions may still be able to modify the database schema, remove triggers or replace the database file.

Production-grade audit requirements would also need appropriate access controls, backups, monitoring and independent compliance review.

</details>

---

## 🔎 Inspecting the Database

<details>
    <summary>click here</summary>

### Using Docker

To inspect the number of workers and audit records:

```powershell
docker compose exec api python -c "from gig_rights.db.session import SessionLocal; from gig_rights.db.models import WorkerModel, AuditLogModel; db=SessionLocal(); print('Workers:', db.query(WorkerModel).count()); print('Audit records:', db.query(AuditLogModel).count()); db.close()"
```

After importing the supplied sample CSV once into a fresh database, the expected result is:

```text
Workers: 50
Audit records: 50
```

### Using SQLite Locally

If the SQLite command-line tool is installed:

```bash
sqlite3 gig_rights.db "SELECT COUNT(*) FROM workers;"
```

```bash
sqlite3 gig_rights.db "SELECT COUNT(*) FROM audit_logs;"
```

These commands inspect the local database, not the Docker named volume.

### Using Python

```python
from gig_rights.db.session import SessionLocal
from gig_rights.db.models import AuditLogModel, WorkerModel

db = SessionLocal()

try:
    workers = db.query(WorkerModel).count()
    audit_records = db.query(AuditLogModel).count()

    print(f"Workers: {workers}")
    ts are generated from saved audit records.

### Downloading a Report

Start the API and open:

[Swagger UI](http://127.0.0.1:8000/docs)

Find:

```text
GET /api/v1/reports/{worker_id}/pdf
```

Enter an existing worker identifier, such as:

```text
W-001
```

Execute the request and download the PDF response.

### Reporting Limitations

The current report is a calculation statement, not a complete payroll payslip.

It does not establish legal compliance independently of the calculation engine.

</details>

---

## 🧪 Testing and Coverage

<details>
    <summary>click here</summary>

Gig-Rights includes unit, integration, regression and property-based tests.

### Run All Tests

```bash
uv run pytest -v
```

Or:

```bash
make test
```

### Run Tests in Docker

```bash
make test-docker
```

### Run Coverage

```bash
uv run pytest
```

</details>

---

## ⚠️ Known Limitations

<details>
    <summary>click here</summary>

Gig-Rights remains a development-stage application.

### Statutory Calculation Validation

The implemented calculations require independent legal and payroll-domain verification before production use.

The application should not be relied upon as the sole authority for statutory holiday entitlements or payments.

### Worker Classification

Classification is based on the supplied contractual information.

It does not replace a full employment-status or contractual assessment.

### Reference-Period Data

The reference calculator currently expects weekly historical pay records.

Support for different payroll frequencies and special statutory circumstances requires further work.

### CLI Functionality

The single-calculation CLI does not currently execute the 52-week reference-period strategy.

### Batch Importing

Batch CSV processing does not provide duplicate-import prevention.

Repeated imports may create additional audit records.

### Database Security

SQLite triggers protect against ordinary audit record modifications but do not provide cryptographic immutability.

### Authentication

The current API does not implement user authentication, role-based authorisation or multi-tenant access controls.

It should not be exposed publicly with real worker information in its current form.

### Payroll Integration

The application does not currently integrate directly with payroll providers.

### Production Deployment

Additional work is required for production configuration, security, operational monitoring, backup procedures and deployment validation.

</details>

---

## 🛣️ Roadmap Features

- [x] **Audit Exports:** Develop structured CSV and Excel audit exports, with any official compliance requirements independently validated.
- [ ] **Anomaly Detection:** Identify unusual pay or working-hour patterns.
- [ ] **Performance Optimisation:** Profile the calculation engine and investigate optimisations where justified.
- [ ] **Statutory Rules Review:** Expand tests and validation against authoritative UK guidance.
- [ ] **Real-Time Compliance Alerts:** Add calculation or classification warnings.
- [ ] **Interactive Dashboard:** Build a frontend using React or Next.js.
- [ ] **Payroll Integrations:** Investigate integrations with Xero, QuickBooks and Sage.
- [ ] **Worker Portal:** Allow workers to view recorded entitlement information.
- [ ] **Multi-Tenant Support:** Investigate PostgreSQL and tenant isolation.

---

**Built by Roy Peters** 😊

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Roy%20Peters-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/roy-p-74980b382/)

---