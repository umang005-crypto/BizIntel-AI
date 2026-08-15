# Agentic SQL Data Analyst

An AI-powered, multi-user data analytics platform that converts natural-language business questions into safe PostgreSQL queries and transforms query results into insights, interactive visualizations, quality evaluations, and downloadable reports.

The system combines **FastAPI, Streamlit, PostgreSQL, LangChain, Google Gemini, RAG, SQL safety validation, JWT authentication, and automated evaluation** to provide an end-to-end conversational analytics experience.

---

## Application Preview

### Authentication
<img width="1910" height="915" alt="image" src="https://github.com/user-attachments/assets/87cac18c-8183-4910-8b1d-4a42e39c68e5" />


### Home Dashboard
<img width="1910" height="915" alt="image" src="https://github.com/user-attachments/assets/ec197058-cc8b-4000-811d-672d0e3bff9b" />

### Dataset Management
<img width="1910" height="915" alt="image" src="https://github.com/user-attachments/assets/c513e126-a4b7-447f-8265-c724bd744667" />

### Query Studio
<img width="1910" height="915" alt="image" src="https://github.com/user-attachments/assets/6ab6dd8d-c786-40e9-9701-2600557a9a74" />

### Analysis Results
<img width="1910" height="915" alt="image" src="https://github.com/user-attachments/assets/dc9c17e5-5173-456c-9f0f-51f505e06932" />

### Interactive Visualization
<img width="1910" height="915" alt="image" src="https://github.com/user-attachments/assets/5acb4678-8c9e-4e36-8242-6163e4d9e7ee" />
<img width="1910" height="915" alt="image" src="https://github.com/user-attachments/assets/a51aa1ba-b9bd-4fa5-83ee-e38d3c562571" />
<img width="1910" height="915" alt="image" src="https://github.com/user-attachments/assets/fd013c0f-7ae3-4673-a665-522f4d9c2c4d" />

### Report History Management
<img width="1910" height="915" alt="image" src="https://github.com/user-attachments/assets/b5ff5c87-55b9-49dd-b084-c47c43907802" />

---

##  Problem Statement

Business users often have data but may not know SQL well enough to analyze it directly.

Agentic SQL Data Analyst allows users to ask questions such as:

```text
Show total sales by customer.
```

or:

```text
Show the quantity trend over date.
```

The platform automatically understands the request, retrieves relevant schema and business context, generates SQL using Gemini, validates the SQL for safety, executes it against PostgreSQL, and presents the result through tables, insights, charts, and reports.

---

##  Key Features

- 🔐 Multi-user authentication
- 🔑 JWT-based authorization
- 🔒 Secure password hashing
- 🔄 Password reset and account recovery
- 📁 CSV/XLSX dataset upload
- 👤 User-specific dataset ownership
- 🧠 Natural-language to SQL generation
- 🔎 RAG-assisted schema retrieval
- 🤖 Google Gemini integration through LangChain
- 🛡️ SQL safety validation
- 🔁 Automatic SQL correction workflow
- 🗄️ PostgreSQL query execution
- 📊 Interactive Plotly visualizations
- 💡 AI-generated business insights
- ✅ SQL quality evaluation
- 📜 Query history
- 📄 Downloadable reports
- 📈 Ecommerce demonstration dashboard
- ⚡ FastAPI REST backend
- 🖥️ Streamlit web interface
- 📚 Automatic Swagger/OpenAPI documentation
- 🧪 Automated security and API tests
- 🔄 Alembic database migrations

---

# System Architecture

```text
                         ┌─────────────────────┐
                         │       User          │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │ Streamlit Frontend  │
                         │       app.py        │
                         └──────────┬──────────┘
                                    │
                              REST API / JWT
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │   FastAPI Backend   │
                         │    api/main.py      │
                         └──────────┬──────────┘
                                    │
                   ┌────────────────┴────────────────┐
                   │                                 │
                   ▼                                 ▼
          Authentication Layer              Agent Controller
          JWT / Password Hashing                    │
                   │                                ▼
                   │                         Conversation Memory
                   │                                │
                   │                                ▼
                   │                           RAG Retriever
                   │                                │
                   │                                ▼
                   │                       LangChain + Gemini
                   │                                │
                   │                                ▼
                   │                         SQL Generation
                   │                                │
                   │                                ▼
                   │                         SQL Validator
                   │                                │
                   │                                ▼
                   │                         Correction Loop
                   │                                │
                   └──────────────┐                 │
                                  ▼                 ▼
                            ┌─────────────────────────┐
                            │       PostgreSQL        │
                            └────────────┬────────────┘
                                         │
                                         ▼
                               SQL Quality Evaluation
                                         │
                        ┌────────────────┼───────────────┐
                        ▼                ▼               ▼
                    Results          Insights         Charts
                        │                │               │
                        └────────────────┼───────────────┘
                                         ▼
                                  Reports + History
```

---

# 🔄 Query Processing Workflow

When a user submits a business question:

```text
Natural Language Question
        ↓
JWT Authentication
        ↓
Dataset Ownership Check
        ↓
Schema Context
        ↓
RAG Retrieval
        ↓
Gemini SQL Generation
        ↓
SQL Safety Validation
        ↓
Correction Loop (if required)
        ↓
Read-Only PostgreSQL Execution
        ↓
SQL Quality Evaluation
        ↓
Business Insights
        ↓
Interactive Visualization
        ↓
History + Report
```

This layered architecture prevents the language model from directly executing unrestricted SQL.

---

# 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Driver | psycopg2 |
| Database Migration | Alembic |
| LLM | Google Gemini |
| LLM Framework | LangChain |
| RAG | FAISS |
| Authentication | JWT |
| Password Security | Passlib |
| Data Processing | Pandas |
| Visualization | Plotly / Matplotlib |
| API Documentation | Swagger / OpenAPI |
| Testing | Pytest |
| Configuration | python-dotenv |

---

# 🔐 Authentication & Security

The application implements a multi-user authentication system.

## Password Security

Passwords are **never stored as plain text**.

Passlib is used to securely hash passwords before they are stored in PostgreSQL.

```text
User Password
     ↓
Password Validation
     ↓
Passlib Hashing
     ↓
Hashed Password
     ↓
PostgreSQL
```

During login, the submitted password is verified against the stored hash.

---

## JWT Authentication

After successful login, the backend generates a JSON Web Token (JWT).

The token contains authentication claims including:

- User ID
- Token version
- Token type
- Issued-at time
- Expiration time
- Unique token identifier

Protected API endpoints require a valid token.

```text
Login
  ↓
Verify Password
  ↓
Generate JWT
  ↓
Frontend receives token
  ↓
Token sent with protected requests
  ↓
Backend validates token
  ↓
Authorized API access
```

---

## Password Recovery

The project also supports password recovery.

```text
Forgot Password
      ↓
Generate Secure Reset Token
      ↓
Store Token Hash
      ↓
Generate Reset Link
      ↓
SMTP Email / Development Console
      ↓
User Chooses New Password
      ↓
Token Validation
      ↓
Password Updated
```

Reset tokens are time-limited and single-use.

---

## SQL Security

Generated SQL is validated before execution.

The system:

- permits read-only SQL
- restricts unsafe SQL operations
- validates generated statements
- prevents unauthorized cross-dataset access
- applies dataset ownership checks
- limits query execution
- bounds returned result sets

The language model therefore does not receive unrestricted database execution capability.

---

# 👥 Multi-User Dataset Isolation

Each uploaded dataset belongs to an authenticated user.

```text
User
  │
  ├── Dataset 1
  │      └── Query History
  │
  ├── Dataset 2
  │      └── Query History
  │
  └── Dataset 3
         └── Query History
```

Dataset ownership is enforced by the backend rather than relying only on frontend state.

---

# 🗄️ Database Models

The application uses SQLAlchemy models including:

### User

Stores:

- account identity
- email
- full name
- hashed password
- role
- account status
- token version
- timestamps

### Dataset

Stores:

- dataset owner
- dataset name
- original filename
- PostgreSQL table name
- column metadata
- row count
- profile information
- creation/update timestamps
- last query time

### QueryHistory

Stores:

- user
- dataset
- natural-language question
- generated SQL
- insight
- result snapshot
- row count
- quality evaluation
- RAG usage
- correction status
- execution time
- report information

### PasswordResetToken

Stores secure metadata required for password recovery.

Raw reset tokens are not persisted directly.

---

# 🧠 RAG — Retrieval-Augmented Generation

RAG provides Gemini with relevant project and database context before SQL generation.

Knowledge sources include:

```text
rag/knowledge_base/
├── schema_context.md
├── business_rules.md
├── sample_queries.md
├── srs_rules.md
└── eval_rules.md
```

The retrieval layer helps provide:

- database schema information
- table relationships
- business rules
- sample SQL patterns
- project constraints
- evaluation rules

This improves SQL generation quality while reducing irrelevant context.

---

# 🤖 LangChain + Gemini

LangChain coordinates the LLM-based components.

It is used for:

- prompt construction
- Gemini integration
- SQL generation
- SQL correction
- conversational memory
- RAG retrieval

The main LLM integration uses Google's Gemini models through LangChain.

---

# 🛡️ SQL Validation & Correction

Generated SQL does not go directly to PostgreSQL.

```text
Gemini
  ↓
Generated SQL
  ↓
SQL Validator
  ↓
Safe?
 ┌───────┴────────┐
YES               NO
 ↓                 ↓
Execute       Correction Loop
                  ↓
             Validate Again
```

This creates an additional safety boundary between AI generation and database execution.

---

# 📊 SQL Quality Evaluation

The evaluation layer checks whether generated SQL matches the user's requested analysis.

Evaluation can consider:

- detected intent
- expected SQL behavior
- required terms
- unexpected or blocked tables
- expected result columns
- query quality

Evaluation metadata is stored with the analysis history where applicable.

---

# 📂 Project Structure

```text
agentic-sql-data-analyst/
│
├── agent1/
│   ├── agent_controller.py
│   ├── agent_workflow.py
│   ├── correction_loop.py
│   ├── memory.py
│   ├── tools.py
│   ├── insights.py
│   ├── chart_generator.py
│   ├── export_report.py
│   └── history_store.py
│
├── api/
│   ├── main.py
│   ├── auth.py
│   ├── security.py
│   ├── dependencies.py
│   └── email_service.py
│
├── database/
│   ├── user_models.py
│   └── migrate.py
│
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       ├── 20260720_0001_initial_multi_user.py
│       └── 20260720_0002_account_recovery_metadata.py
│
├── practice/
│   ├── config.py
│   ├── load_data.py
│   ├── prompt_template.py
│   ├── run_query.py
│   ├── schema_reader.py
│   ├── sql_generator.py
│   └── sql_validator.py
│
├── rag/
│   ├── build_index.py
│   ├── retriever.py
│   └── knowledge_base/
│
├── evals/
│   ├── sql_quality_evaluator.py
│   ├── rag_evaluator.py
│   ├── eval_cases.py
│   └── run_evals.py
│
├── tests/
│   ├── test_api_contract.py
│   ├── test_auth_security.py
│   ├── test_dataset_ownership.py
│   ├── test_migration_bootstrap.py
│   ├── test_dashboard_endpoints.py
│   ├── test_report_export.py
│   ├── test_sql_validator.py
│   └── test_tools_security.py
│
├── app.py
├── api_client.py
├── frontend_utils.py
├── main.py
├── alembic.ini
├── pytest.ini
├── requirements.txt
├── .env.example
├── run_backend.cmd
├── run_frontend.cmd
└── setup_windows.cmd
```

---

# ⚙️ Installation

## 1. Clone Repository

```bash
git clone https://github.com/ChakraborttySouvik/agentic-sql-data-analyst.git
cd agentic-sql-data-analyst
```

---

## 2. Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔧 Environment Configuration

Create `.env` from `.env.example`.

Example:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

DB_HOST=localhost
DB_NAME=analyst_db
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_PORT=5432

API_BASE_URL=http://127.0.0.1:8000

JWT_SECRET_KEY=replace_with_a_long_random_secret
JWT_ACCESS_TOKEN_MINUTES=60

APP_ENV=development
```

Never commit the `.env` file or expose API keys/database credentials publicly.

---

# 🗃️ Database Setup

Create a PostgreSQL database:

```text
analyst_db
```

Then configure its credentials in `.env`.

---

## Run Database Migrations

The application uses **Alembic** for version-controlled database schema migrations.

Run:

```bash
python -m database.migrate
```

A successful migration should finish with:

```text
Database schema is at the latest revision.
```

---

# 📦 Load Demo Ecommerce Data

The repository contains sample ecommerce CSV files:

```text
practice/customers.csv
practice/products.csv
practice/orders.csv
practice/order_items.csv
```

Load them using:

```bash
python -m practice.load_data
```

---

# 🔎 Build RAG Index

Build the local vector index:

```bash
python -m rag.build_index
```

Generated vector-index files should remain local and do not need to be committed to Git.

---

# ▶️ Running the Application

Two processes are required.

## Terminal 1 — FastAPI Backend

```bash
uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

Backend:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

---

## Terminal 2 — Streamlit Frontend

```bash
streamlit run app.py
```

Frontend:

```text
http://localhost:8501
```

---

# 🌐 Main API Capabilities

The FastAPI backend provides endpoints for:

### Authentication

```text
POST   /auth/register
POST   /auth/login
GET    /auth/me
POST   /auth/forgot-password
POST   /auth/reset-password
POST   /auth/change-password
```

### Dataset Management

```text
POST   /datasets/upload
GET    /datasets
GET    /datasets/{dataset_id}
PUT    /datasets/{dataset_id}
DELETE /datasets/{dataset_id}
GET    /datasets/{dataset_id}/preview
GET    /datasets/{dataset_id}/download
```

### Analytics

```text
POST   /query
POST   /query/demo
```

### History & Reports

```text
GET    /history
DELETE /history
GET    /history/{dataset_id}
DELETE /history/item/{history_id}
GET    /reports/{history_id}/download
```

### Dashboard

The backend also provides endpoints for dashboard metrics, revenue analysis, products, orders, countries, and monthly trends.

Interactive API documentation is automatically generated by FastAPI at `/docs`.

---

# 💬 Example Questions

Users can ask questions such as:

```text
Show the first 20 records.
```

```text
What is the total quantity by customer name?
```

```text
Which customer has the highest average quantity?
```

```text
Show the quantity trend over date.
```

For the ecommerce demo:

```text
Show total revenue.
```

```text
Show revenue by category.
```

```text
Show the top 5 products by revenue.
```

```text
Show monthly revenue trend.
```

---

# 🧪 Testing

The project uses Pytest.

Run:

```bash
pytest
```

The test suite covers areas including:

- API contracts
- authentication security
- dataset ownership
- migration bootstrap
- SQL validation
- correction security
- tool security
- dashboard endpoints
- report generation
- frontend/API helper behavior

---

# 🔒 Security Design Summary

The platform applies multiple security layers:

```text
Authentication
      ↓
JWT Verification
      ↓
Dataset Ownership
      ↓
RAG-Grounded Generation
      ↓
SQL Policy Validation
      ↓
Read-Only Execution
      ↓
Bounded Results
      ↓
Auditable History
```

Security-sensitive credentials are supplied through environment variables rather than hard-coded into the source code.

---

# 🚀 Future Enhancements

Potential extensions include:

- Docker/container deployment
- Redis-backed distributed rate limiting
- additional database connectors
- role-based access control
- cloud deployment
- expanded automated evaluation
- additional visualization types
- enterprise SSO
- larger-scale vector databases
- monitoring and observability

---

# 🎓 Project Context

This project was developed as part of the **PG Diploma in Big Data Analytics (PGCP-BDA)** program at **C-DAC Bengaluru**.

The objective is to demonstrate the integration of:

- Generative AI
- Retrieval-Augmented Generation
- Natural-Language-to-SQL
- Database engineering
- Backend API development
- Authentication and security
- Data analytics
- Interactive visualization
- Automated evaluation

into a single end-to-end analytics platform.

---

# 📄 License

This project is available under the MIT License.

---

## ⭐ Agentic SQL Data Analyst

**Ask questions in natural language. Generate safe SQL. Analyze data intelligently.**
