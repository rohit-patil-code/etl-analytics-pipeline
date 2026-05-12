# ETL Analytics Pipeline with Tableau Dashboard

![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-black?style=for-the-badge&logo=flask&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.2-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Tableau](https://img.shields.io/badge/Tableau-Dashboard-E97627?style=for-the-badge&logo=tableau&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=for-the-badge&logo=docker&logoColor=white)

A production-grade, modular **ETL (Extract, Transform, Load) Data Pipeline** designed to ingest data from REST APIs and dirty CSV files, clean and aggregate metrics using **Pandas**, log multi-stage audit runs into **PostgreSQL**, expose control interfaces via **Flask**, and power premium executive insights in **Tableau**.

This repository is optimized to serve as a showcase project for **Fresher Data Analysts, Junior Analysts, Analytics Engineers, and Python Backend Engineers**.

---

## 📊 System Architecture & Data Flow

```mermaid
graph TD
    %% Sources
    API["🌐 Public REST API (fakestoreapi.com)"]
    CSV["📄 Messy Sales CSV (data/sample_sales.csv)"]

    %% Extraction Layer
    subgraph Extraction Layer
        E_API["extract/api_extractor.py"]
        E_CSV["extract/csv_extractor.py"]
    end

    %% Staging Audit
    DB_RAW[("🗄️ DB: raw_data (Audit Staging)")]

    %% Validation Layer
    subgraph Quality Control & Validation
        VAL["validation/validator.py"]
        DB_VAL[("🗄️ DB: validation_logs")]
    end

    %% Transformation Layer
    subgraph Transformation Layer
        TRANS["transform/transformer.py (Pandas Clean/Merge)"]
    end

    %% Loading Layer
    subgraph Core Storage Layer
        DB_PROC[("🗄️ DB: processed_data (Clean Reporting)")]
        DB_RUNS[("🗄️ DB: pipeline_runs (Lifecycle Audit)")]
        CSV_EXP["📁 CSV Output (data/exports/)"]
    end

    %% Visualization Layer
    TAB["📈 Tableau Executive Dashboard"]

    %% Connections
    API --> E_API
    CSV --> E_CSV
    E_API --> DB_RAW
    E_CSV --> DB_RAW
    E_CSV --> VAL
    VAL -- "Invalid Rows" --> DB_VAL
    VAL -- "Valid Rows" --> TRANS
    E_API --> TRANS
    TRANS --> DB_PROC
    TRANS --> CSV_EXP
    DB_PROC --> TAB
    CSV_EXP --> TAB
```

---

## 🗄️ Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    PIPELINE_RUNS ||--o{ RAW_DATA : "audits"
    PIPELINE_RUNS ||--o{ PROCESSED_DATA : "loads"
    PIPELINE_RUNS ||--o{ VALIDATION_LOGS : "tracks_failures"

    PIPELINE_RUNS {
        int run_id PK
        timestamp start_time
        timestamp end_time
        string status
        int records_extracted
        int records_loaded
        string error_message
    }

    RAW_DATA {
        int id PK
        int run_id FK
        string source
        text payload
        timestamp created_at
    }

    PROCESSED_DATA {
        int id PK
        int run_id FK
        string transaction_id
        int product_id
        string product_title
        string product_category
        float price
        int quantity
        float total_amount
        string transaction_date
    }

    VALIDATION_LOGS {
        int log_id PK
        int run_id FK
        string record_identifier
        string error_type
        string error_details
        timestamp created_at
    }
```

---

## 🚀 Quickstart & Setup Guide

### 1. Local Python Setup (Without Docker)

1. **Clone the repository and install dependencies**:
   ```bash
   git clone https://github.com/yourusername/etl-analytics-pipeline.git
   cd etl-analytics-pipeline
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**:
   Copy the example template to create your live environment file.
   ```bash
   cp .env.example .env
   ```

3. **Provision PostgreSQL Database**:
   Execute the schema definition script inside your PostgreSQL client/pgAdmin:
   ```bash
   psql -U postgres -d etl_analytics -f schema.sql
   ```

4. **Run the ETL Pipeline Execution**:
   ```bash
   python main.py --run
   ```

5. **Start Continuous Background Scheduled Execution**:
   ```bash
   python main.py --schedule
   ```

---

### 2. Full Containerized Docker Setup

To run both the PostgreSQL Database and the Flask API Server simultaneously with automatic schema setup:

```bash
# Build and boot services in detached mode
docker-compose up --build -d

# Monitor real-time logs
docker-compose logs -f
```

---

## 🌐 REST API Interface Reference

Once booted (`python -m api.app` or via Docker Compose), access these endpoints at `http://localhost:5000`:

| Method | Endpoint | Description | Response Details |
| :--- | :--- | :--- | :--- |
| **GET** | `/` | API Health Check | Confirms runtime engine operational |
| **POST** | `/api/run-pipeline` | Trigger ETL execution | Full row counts, extraction logic summaries |
| **GET** | `/api/data/processed`| Retrieve clean analytical table | JSON records supporting `limit` & `offset` |
| **GET** | `/api/logs` | Auditing & QC history | Lists recent run logs and row-level failures |
| **GET** | `/api/metrics` | High-level summary KPI reports | Pre-aggregated category revenue tables |

---

## 📈 Tableau Visualization Layer

Detailed specifications for assembling your professional dashboard are located in the dedicated **[Tableau Dashboard Creation Guide](dashboard/tableau_guide.md)**. 

### Recommended Dashboard Charts to Build:
1. **Executive KPI Cards**: Showing **Total Revenue**, **Total Units Sold**, and **AOV**.
2. **Horizontal Bar Chart**: Mapping **Category-Wise Revenue Concentration**.
3. **Continuous Area Chart**: Graphing **Daily Sales Trends**.
4. **Audit Metrics Pie Chart**: Comparing **Clean Ingested Records** vs **Anomalies Handled**.

---

## 🎯 Key Resume Impacts & Interview Talking Points

Include these targeted bullet points directly on your fresher resume under **Projects**:

- **End-to-End ETL Architecture**: Architected a production-style multi-source Python ETL pipeline ingesting complex JSON catalog endpoints and dirty relational CSV transactions using **Pandas**, feeding structured **PostgreSQL** star schemas.
- **Data Quality & Anomaly Isolation**: Developed custom schema consistency and business rule validation modules, isolating 15% of corrupted transactional records into dedicated QC reporting tables to prevent financial metric distortion.
- **Robust Lineage Tracking**: Enforced immutable staging preservation of raw HTTP API strings alongside runtime job execution logs using **SQLAlchemy** to guarantee full audit trace lineage.
- **Modular Microservice API**: Built a highly accessible **Flask** backend API layer serving pre-aggregated KPI tables and programmatic execution webhooks with built-in export file fallback logic.
- **Executive Tableau Dashboarding**: Integrated analytical tables directly into customized **Tableau** dashboards featuring dynamic parameter actions, category-revenue concentration indicators, and interactive trend drill-downs.
