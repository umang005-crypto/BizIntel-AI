# BizIntel AI — Human-Governed Business Intelligence Copilot

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?logo=mysql&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C)
![Gemini](https://img.shields.io/badge/Google_Gemini-4285F4)
![FAISS](https://img.shields.io/badge/FAISS-Vector_Search-blue)
![Plotly](https://img.shields.io/badge/Plotly-Visualization-3F4F75)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Overview

**BizIntel AI** is an AI-powered business intelligence copilot that enables users to query relational databases using natural language, generate SQL, analyze business KPIs, visualize results and obtain contextual business insights.

Unlike conventional Text-to-SQL applications that automatically execute AI-generated queries, BizIntel AI incorporates a **Human-in-the-Loop (HITL)** architecture, allowing analysts to review, modify, approve or reject SQL before database execution.

The platform also integrates a verified analyst-feedback retrieval mechanism that enables previously validated SQL queries and business explanations to inform future query generation without retraining the underlying language model.

## Problem Statement

Traditional business intelligence workflows require analysts to manually translate business requirements into SQL queries, validate business logic, retrieve data and prepare actionable reports.

Existing AI-powered Text-to-SQL systems introduce additional challenges:

- Incorrect SQL generation and hallucinated database schemas.
- Misinterpretation of business metrics and KPI definitions.
- Unauthorized or unsafe database operations.
- Incorrect business logic despite successful query execution.
- Limited reuse of previously validated analytical knowledge.
- Lack of transparency and accountability in AI-generated analysis.

BizIntel AI addresses these challenges through retrieval-augmented generation, deterministic SQL validation, mandatory human approval and verified knowledge reuse.

## Key Features

### Natural Language to SQL

- Converts business questions into MySQL-compatible SQL queries.
- Retrieves live database schema information.
- Incorporates business rules and contextual knowledge.
- Supports joins, aggregations, subqueries, CTEs and window functions.

### Retrieval-Augmented Generation

- FAISS-based vector retrieval.
- Gemini-powered semantic embeddings.
- Schema-aware contextual SQL generation.
- Retrieval of business rules and reference SQL examples.
- Transparent retrieval-source tracking.

### Human-in-the-Loop Governance

- Mandatory analyst approval before executing generated SQL.
- Editable SQL proposals.
- Deterministic validation of modified queries.
- Revision-controlled approval workflow.
- Query rejection and analyst feedback.
- Protection against stale approvals and duplicate execution.

### Verified Analyst Feedback RAG

- Stores analyst-verified SQL queries and business explanations.
- Generates semantic embeddings for verified knowledge.
- Retrieves relevant historical examples using cosine similarity.
- Maintains user-specific knowledge isolation.
- Supports knowledge revocation.
- Requires explicit consent for external embedding and feedback reuse.

### Business Analytics and Visualization

- Automated KPI calculations.
- Revenue and customer behavior analysis.
- Product and category performance analysis.
- Order status and operational analysis.
- Dynamic bar charts, line charts, scatter plots and KPI indicators.
- Downloadable analytical results in CSV format.

### AI-Powered Business Insights

- Generates contextual interpretations of executed SQL results.
- Identifies business trends and performance patterns.
- Provides data-grounded recommendations.
- Separates observed facts from inferred business explanations.
- Persists generated insights for future reference.

### Security and Accountability

- JWT-based authentication.
- User-specific analysis history.
- Read-only MySQL execution credentials.
- Restricted database table access.
- SQL injection and unsafe-operation safeguards.
- Query execution time and result-size limits.
- Persistent SQL approval and execution records.

## System Architecture

```mermaid
flowchart TD
    A[Business User] --> B[Streamlit Interface]
    B --> C[FastAPI Backend]
    C --> D[Query Controller]

    D --> E[Live MySQL Schema]
    D --> F[Static Knowledge RAG]
    D --> G[Verified Feedback RAG]

    E --> H[Gemini SQL Generator]
    F --> H
    G --> H

    H --> I[Deterministic SQL Validator]
    I --> J[Human Review]

    J -->|Edit| I
    J -->|Reject| K[Rejected Proposal]
    J -->|Approve| L[Approved SQL Executor]

    L --> M[(Read-only MySQL Database)]
    M --> N[Business Analytics Engine]

    N --> O[Interactive Visualization]
    N --> P[AI Business Insights]
    N --> Q[Persistent Analysis History]

    Q --> R[Analyst Business Verification]
    R --> S[Verified Feedback Store]
    S --> T[Semantic Embeddings]
    T --> G
```

## Application Workflow

1. The user submits a natural language business question.
2. The system retrieves the relevant database schema and business rules.
3. Previously verified analyst knowledge is retrieved when enabled.
4. Gemini generates a contextual MySQL query.
5. The deterministic validator checks the generated SQL.
6. The analyst reviews, edits, approves or rejects the query.
7. The approved SQL revision is executed using restricted database credentials.
8. The analytics engine processes the retrieved results.
9. Interactive visualizations and optional AI-generated insights are displayed.
10. The analyst can separately verify business correctness and store the analysis as reusable knowledge.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | MySQL |
| Database Connectivity | PyMySQL, SQLAlchemy |
| Large Language Model | Google Gemini |
| LLM Integration | LangChain |
| Vector Database | FAISS |
| Embedding Model | Gemini Embedding |
| Feedback Retrieval | NumPy, Cosine Similarity |
| Data Processing | Pandas, NumPy |
| Data Visualization | Plotly |
| Authentication | JWT |
| API Documentation | Swagger UI |
| Evaluation | Custom Python Benchmark Framework |
| Version Control | Git, GitHub |

## Database Architecture

The application uses a relational e-commerce dataset containing 3,350 records across four analytical tables.

| Table | Records | Description |
|---|---:|---|
| customers | 300 | Customer information and registration details |
| products | 50 | Product information and categories |
| orders | 1,000 | Order dates, customers and order statuses |
| order_items | 2,000 | Product quantities and recorded unit prices |
| **Total** | **3,350** | **Analytical records** |

### Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : references

    CUSTOMERS {
        int customer_id PK
        string country
        date signup_date
    }

    PRODUCTS {
        int product_id PK
        string product_name
        string category
    }

    ORDERS {
        int order_id PK
        int customer_id FK
        date order_date
        string status
    }

    ORDER_ITEMS {
        bigint item_id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal price
    }
```

Additional application tables manage authentication, SQL approvals, stored analytical results, analysis history and verified analyst feedback.

## Business Intelligence Capabilities

| Business Domain | Supported Analysis |
|---|---|
| Sales Analytics | Completed revenue, revenue trends and revenue contribution |
| Customer Analytics | Customer segmentation, repeat purchase behavior and activation |
| Product Analytics | Product rankings, category performance and recorded quantities |
| Operational Analytics | Order completion, cancellation and return rates |
| Data Quality | Missing order items, inactive customers and incomplete records |
| Strategic Analytics | Revenue concentration, customer contribution and cumulative performance |

### Example Business Questions

- Which product category generates the highest completed revenue?
- What percentage of registered customers have placed an order?
- Which customers contribute to 80% of total completed revenue?
- What is the monthly completed-order growth rate?
- Which products have the highest revenue within each category?
- What percentage of completed orders contain recorded items?
- Which countries generate the highest revenue per registered customer?
- How many customers purchased products from every category?
- What percentage of completed revenue comes from repeat customers?

## Performance Evaluation

BizIntel AI was evaluated through a custom A/B benchmarking framework consisting of **50 business-oriented questions and 100 SQL generation attempts**.

The benchmark evaluates five SQL categories, with ten questions per category.

### Experimental Configurations

**Baseline Configuration**

- Static knowledge-base RAG.
- Live database schema retrieval.
- Business-rule contextualization.
- Gemini SQL generation.

**Enhanced Configuration**

- All baseline capabilities.
- Verified analyst-feedback retrieval.
- Semantic similarity-based historical knowledge reuse.

Both configurations use the same database, evaluation questions, SQL validation framework and human approval mechanism.

### Original Benchmark Results

| Performance Metric | Baseline | Enhanced |
|---|---:|---:|
| SQL Validity Rate | 98% | 98% |
| Execution Success Rate | 96% | 98% |
| Execution Accuracy | 88% | 88% |
| Semantic Accuracy | 80% | 80% |
| Joint Accuracy | 78% | 80% |
| Feedback Retrieval Coverage | 0% | 70% |
| Human Rejection Rate | 0% | 0% |
| Mean Generation Latency | 5.642s | 6.960s |

**Post-review joint accuracy: 92% (developer-reported corrected evaluation; pending reconciliation with the original benchmark artifacts).**

### Category-wise Execution Accuracy

| SQL Category | Baseline | Enhanced |
|---|---:|---:|
| Aggregation and Filtering | 100% | 90% |
| Multi-table Joins | 100% | 100% |
| Subqueries and CTEs | 60% | 60% |
| Window Functions | 80% | 90% |
| Advanced Business KPIs | 100% | 100% |
| **Overall Execution Accuracy** | **88%** | **88%** |

### Benchmark Highlights

- 100 SQL generation attempts across 50 unique business questions.
- 98% SQL validity across both configurations.
- 98% execution success in the enhanced configuration.
- 88% overall execution accuracy.
- 100% execution accuracy in multi-table joins.
- 100% execution accuracy in advanced business KPI analysis.
- Window-function accuracy increased from 80% to 90%.
- 70% verified-feedback retrieval coverage using five reference examples.
- Mean enhanced SQL generation latency of 6.96 seconds.

### Key Research Findings

The enhanced configuration demonstrated modest improvements in execution reliability and window-function performance. Overall execution accuracy remained unchanged in the original benchmark.

The experiment also highlighted the distinction between syntactically valid SQL, successful database execution, correct analytical results and correct business logic.

These findings reinforce the importance of human governance and empirical evaluation in AI-powered business intelligence applications.

## Evaluation Framework

The custom evaluation framework measures:

| Metric | Definition |
|---|---|
| SQL Validity | Percentage of generated queries accepted by the validator |
| Execution Success | Percentage of attempts successfully executed |
| Execution Accuracy | Percentage of attempts matching reference results |
| Semantic Accuracy | Percentage of attempts assessed as logically correct |
| Joint Accuracy | Percentage satisfying both execution and semantic correctness |
| Feedback Coverage | Percentage of attempts retrieving verified knowledge |
| Generation Latency | Time required to generate a SQL proposal |

The evaluation framework includes:

- Reference SQL queries and frozen ground-truth results.
- Dataset integrity verification using SHA-256 fingerprints.
- Automated result comparison.
- Manual semantic verification.
- Alternating baseline and enhanced execution order.
- Checkpoint-based benchmark recovery.
- Category-wise performance analysis.
- JSON and CSV report generation.

## Project Structure

```text
BizIntel-AI/
│
├── agent1/
│   ├── agent_controller.py
│   ├── approval_store.py
│   ├── approved_executor.py
│   ├── business_analytics.py
│   ├── ai_insights.py
│   ├── insight_service.py
│   ├── feedback_store.py
│   ├── feedback_service.py
│   ├── result_store.py
│   ├── history_store.py
│   ├── visualization.py
│   └── tools.py
│
├── api/
│   ├── main.py
│   ├── approvals.py
│   ├── feedback.py
│   └── dependencies.py
│
├── database/
│   └── user_models.py
│
├── practice/
│   ├── config.py
│   ├── load_data.py
│   ├── schema_reader.py
│   ├── sql_generator.py
│   └── sql_validator.py
│
├── rag/
│   ├── knowledge_base/
│   │   ├── business_rules.md
│   │   ├── schema_context.md
│   │   ├── sample_queries.md
│   │   ├── eval_rules.md
│   │   └── srs_rules.md
│   ├── build_index.py
│   ├── retriever.py
│   ├── feedback_embeddings.py
│   └── feedback_retriever.py
│
├── evaluation/
│   ├── datasets/
│   │   ├── pilot_questions.json
│   │   └── final_questions.json
│   ├── results/
│   │   ├── final_ground_truth.json
│   │   ├── final_benchmark.json
│   │   ├── final_benchmark_summary.json
│   │   └── final_benchmark_details.csv
│   ├── result_comparator.py
│   ├── verify_final_ground_truth.py
│   ├── freeze_final_ground_truth.py
│   ├── run_final_benchmark.py
│   └── final_metrics.py
│
├── app.py
├── api_client.py
├── feedback_ui.py
├── frontend_utils.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.11
- MySQL Server
- Google Gemini API key
- Git

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd BizIntel-AI
```

### 2. Create a Virtual Environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

For Windows:

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file containing the required application configuration.

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

DB_HOST=localhost
DB_PORT=3306
DB_NAME=bizintel_ai

DB_USER=your_setup_user
DB_PASSWORD=your_setup_password

DB_READ_USER=bizintel_reader
DB_READ_PASSWORD=your_read_password

DB_APP_USER=bizintel_app
DB_APP_PASSWORD=your_app_password

DB_HISTORY_USER=bizintel_history
DB_HISTORY_PASSWORD=your_history_password
```

Configure any additional authentication variables required by the backend.

Never commit API keys, database passwords or authentication secrets to GitHub.

### 5. Configure the Database

Create the MySQL database, analytical tables, application tables and restricted database accounts before starting the application.

Load the analytical dataset:

```bash
python -m practice.load_data
```

### 6. Build the Static RAG Index

```bash
python -m rag.build_index
```

### 7. Start the FastAPI Backend

```bash
uvicorn api.main:app --reload
```

API documentation:

```text
http://localhost:8000/docs
```

### 8. Start the Streamlit Frontend

Open a separate terminal:

```bash
source .venv/bin/activate
streamlit run app.py
```

Application:

```text
http://localhost:8501
```

## Running the Evaluation

Generate the reference results:

```bash
python -m evaluation.verify_final_ground_truth
```

Review and freeze the ground truth:

```bash
python -m evaluation.freeze_final_ground_truth
```

Run the final A/B benchmark:

```bash
python -m evaluation.run_final_benchmark
```

Generate the performance report:

```bash
python -m evaluation.final_metrics
```

The benchmark supports checkpoint recovery, allowing interrupted evaluations to resume without repeating completed attempts.

The generated CSV results can also be imported into Power BI or Tableau for additional performance analysis.

## Security Design

BizIntel AI follows a defense-in-depth approach to database interaction.

- Generated SQL cannot execute through the standard analytical workflow without human approval.
- Edited queries must pass SQL validation before approval.
- Execution is restricted to the approved SQL revision.
- Analytical database credentials have read-only permissions.
- Authentication and ownership checks restrict access to user-specific analyses.
- Verified feedback remains isolated by user.
- External AI processing requires consent for stored-result insights and verified-feedback reuse.
- Execution results and approval states are persisted for accountability.

These safeguards reduce operational risks but do not replace a comprehensive production security audit.

## Limitations

- Evaluation is based on a single relational database and 50 unique questions.
- Verified feedback retrieval currently uses a limited reference knowledge collection.
- Complex subqueries and multi-stage aggregations remain challenging.
- Semantic evaluation depends on manual analyst judgment.
- Feedback retrieval increases generation latency.
- LLM responses can vary between repeated runs.
- External AI functionality depends on API availability and rate limits.
- Benchmark results do not establish generalized production performance.

## Future Enhancements

- Support for additional database engines.
- Automated schema onboarding.
- Larger verified business knowledge collections.
- Hybrid semantic and keyword retrieval.
- Advanced SQL semantic validation.
- Multi-database analytical workflows.
- Enterprise role-based access control.
- Automated business report generation.
- Power BI integration.
- Cloud deployment and production monitoring.
- Larger external benchmarks and repeated experimental trials.

## Conclusion

BizIntel AI demonstrates how generative AI, relational databases, business analytics and human governance can be integrated into a unified analytical platform.

Rather than treating AI-generated SQL as inherently trustworthy, the system emphasizes contextual generation, deterministic validation, analyst accountability and measurable performance.

The project combines practical data analytics with modern AI engineering to support transparent, controlled and data-driven business decision-making.

## Acknowledgments

This project builds upon an existing agentic SQL data analyst codebase and extends it with MySQL integration, human-governed SQL execution, verified analyst-feedback retrieval, persistent analytical workflows and comparative performance evaluation.

Technologies and frameworks used include Google Gemini, LangChain, FAISS, MySQL, FastAPI, Streamlit and Plotly.


## Author

**Umang Yadav**

B.Tech — Electronics and Communication Engineering

Interests: Data Analytics, Business Intelligence, SQL, Machine Learning and Generative AI.


## License

Original contributions to BizIntel AI are licensed under the
[MIT License](LICENSE).

Copyright © 2026 Umang Yadav.

Third-party and upstream components remain subject to their
respective licensing terms.
