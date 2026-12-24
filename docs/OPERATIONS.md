# BizIntel AI — Operations Guide

## Supported runtime

- Python 3.11
- MySQL 8.0 or compatible version
- Gemini API access
- FastAPI
- Streamlit

## First-time setup

Create a Python 3.11 virtual environment:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

On Windows, activate the environment using:

```powershell
.venv\Scripts\Activate.ps1
```

## Environment configuration

Copy `.env.example` to `.env` and configure:

- Gemini API credentials
- MySQL connection settings
- Setup database credentials
- Read-only database credentials
- Application database credentials
- History database credentials
- JWT signing secret

Generate a secure JWT secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Never commit actual credentials.

## Database initialization

For a fresh installation:

```bash
mysql -u root -p < database/schema.sql
```

Create a private copy of database/permissions.sql outside
the repository. Replace its password placeholders with
unique secure passwords.

Execute the private permissions script using an authorized
MySQL administrator account.

Configure the matching credentials in .env.

Do not apply fresh-install scripts blindly to an existing
production database.

## Load business data

```bash
python -m practice.load_data
```

Expected dataset:

| Table | Records |
|---|---:|
| customers | 300 |
| products | 50 |
| orders | 1000 |
| order_items | 2000 |

The loader rejects imports into nonempty business tables
to prevent duplicate records.

## Build the RAG index

```bash
python -m rag.build_index
```

The generated vector index is stored locally and excluded
from version control.

Only load trusted local vector indexes.

## Start the backend

```bash
python -m uvicorn api.main:app \
  --host 127.0.0.1 --port 8000
```

## Start the frontend

In a separate terminal with the virtual environment active:

```bash
python -m streamlit run app.py
```

## Service endpoints

- Frontend: http://localhost:8501
- API documentation: http://127.0.0.1:8000/docs
- Health endpoint: http://127.0.0.1:8000/health

## Human-governed execution

Generated analytical SQL must pass validation and receive
explicit human approval before execution.

Edited SQL must be revalidated and approved again.

The execution gate checks approval ownership, revision,
status and expiration.

Business correctness verification is a separate action
performed after reviewing executed results.

## Database security

The application separates database access into:

- Reader account: SELECT on business tables.
- Application account: restricted application metadata access.
- History account: restricted analysis history access.

Generated SQL uses the read-only database account.

The setup administrator account must not be used for
generated analytical queries.

## Verified analyst knowledge

Analysts may verify completed analyses and optionally
generate embeddings with explicit consent.

Verified feedback is user-specific and can be revoked.

Historical feedback provides retrieval context rather than
overriding current schema, business rules or SQL validation.

## Testing

Run selected deterministic regression tests:

```bash
python -m pytest \
  tests/test_sql_validator.py \
  tests/test_mysql_validator.py \
  tests/test_correction_security.py \
  evaluation/test_result_comparator.py \
  test_business_analytics.py \
  test_visualization.py \
  test_feedback_retriever.py -q
```

Live integration tests require configured MySQL and Gemini
services. Some tests create persistent test records.

Use an isolated database for integration testing.

## Evaluation

The evaluation framework compares static RAG against
static RAG augmented with verified analyst feedback.

The final benchmark contains 50 questions evaluated under
two configurations, producing 100 attempts.

Benchmark reproduction requires the corresponding dataset,
ground truth, verified feedback and model configuration.

## Current limitations

- Uploaded dataset analysis is disabled.
- The project is intended for local demonstration.
- SQL validation is not a substitute for database permissions.
- AI-generated insights require analyst review.
- Production deployment requires additional security testing.
- Legacy migration and launcher scripts are not part of
  the verified MySQL installation procedure.

## Production considerations

Before production deployment:

- Use HTTPS and secure secret management.
- Restrict CORS and trusted hosts.
- Configure secure password reset delivery.
- Implement centralized logging and monitoring.
- Establish database backup and retention policies.
- Review concurrency, rate limiting and failure recovery.
- Conduct independent security testing.
