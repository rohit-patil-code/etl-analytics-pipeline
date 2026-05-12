-- ====================================================================
-- ETL Analytics Pipeline - PostgreSQL Schema Definitions
-- ====================================================================

-- 1. Pipeline Execution Tracking Table
CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id SERIAL PRIMARY KEY,
    start_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    status VARCHAR(50) NOT NULL DEFAULT 'RUNNING',
    records_extracted INT DEFAULT 0,
    records_loaded INT DEFAULT 0,
    error_message TEXT
);

-- 2. Raw Ingested Data Store (Audit Trail)
CREATE TABLE IF NOT EXISTS raw_data (
    id SERIAL PRIMARY KEY,
    run_id INT NOT NULL REFERENCES pipeline_runs(run_id) ON DELETE CASCADE,
    source VARCHAR(100) NOT NULL,
    payload TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 3. Transformed & Processed Analytical Data Store
CREATE TABLE IF NOT EXISTS processed_data (
    id SERIAL PRIMARY KEY,
    run_id INT NOT NULL REFERENCES pipeline_runs(run_id) ON DELETE CASCADE,
    transaction_id VARCHAR(100) NOT NULL,
    product_id INT NOT NULL,
    product_title VARCHAR(255),
    product_category VARCHAR(100),
    price DOUBLE PRECISION NOT NULL,
    quantity INT NOT NULL,
    total_amount DOUBLE PRECISION NOT NULL,
    transaction_date VARCHAR(50),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Index for speedy analytics grouping and lookups
CREATE INDEX IF NOT EXISTS idx_processed_transaction_id ON processed_data(transaction_id);
CREATE INDEX IF NOT EXISTS idx_processed_category ON processed_data(product_category);

-- 4. Quality Control & Validation Failure Logs
CREATE TABLE IF NOT EXISTS validation_logs (
    log_id SERIAL PRIMARY KEY,
    run_id INT NOT NULL REFERENCES pipeline_runs(run_id) ON DELETE CASCADE,
    record_identifier VARCHAR(100),
    error_type VARCHAR(100) NOT NULL,
    error_details TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
