import os
from config.settings import BASE_DIR
from utils.db import init_db
from utils.logger import logger
from extract.api_extractor import APIExtractor
from extract.csv_extractor import CSVExtractor
from validation.validator import DataValidator
from transform.transformer import DataTransformer
from load.loader import DataLoader

def run_etl_pipeline() -> dict:
    """
    Orchestrates the entire end-to-end ETL execution workflow.
    Suitable for invocation via CLI, scheduled loops, or Flask API triggers.
    """
    logger.info("=== Starting ETL Analytics Pipeline Execution ===")
    
    # 1. Initialize DB structures if available
    init_db()
    
    loader = DataLoader()
    run_id = loader.create_pipeline_run()
    
    # Define CSV sample file path
    sample_csv_path = BASE_DIR / "data" / "sample_sales.csv"
    
    # 2. Extraction Phase
    api_extractor = APIExtractor()
    api_result = api_extractor.extract_products()
    if api_result["status"] == "SUCCESS":
        loader.load_raw_data(run_id, source="API_Products", payload=api_result["raw_payload"])
    else:
        logger.error("Critical API extraction error. Setting status to FAILED.")
        loader.update_pipeline_run_status(run_id, status="FAILED", extracted_count=0, loaded_count=0, error_msg=api_result.get("error"))
        return {"status": "FAILED", "step": "API_Extraction", "error": api_result.get("error")}

    csv_extractor = CSVExtractor(sample_csv_path)
    csv_result = csv_extractor.extract_sales_transactions()
    if csv_result["status"] == "SUCCESS":
        loader.load_raw_data(run_id, source="CSV_Sales", payload=csv_result["raw_payload"])
        sales_df = csv_result["df"]
    else:
        logger.error("Critical CSV extraction error. Setting status to FAILED.")
        loader.update_pipeline_run_status(run_id, status="FAILED", extracted_count=len(api_result["data"]), loaded_count=0, error_msg=csv_result.get("error"))
        return {"status": "FAILED", "step": "CSV_Extraction", "error": csv_result.get("error")}

    total_extracted = len(api_result["data"]) + len(sales_df)

    # 3. Validation Phase
    validator = DataValidator()
    if not validator.validate_schema(sales_df):
        error_msg = "CSV Schema validation failed. Missing structural columns."
        loader.update_pipeline_run_status(run_id, status="FAILED", extracted_count=total_extracted, loaded_count=0, error_msg=error_msg)
        return {"status": "FAILED", "step": "Schema_Validation", "error": error_msg}

    val_result = validator.validate_records(sales_df)
    loader.load_validation_logs(run_id, val_result["validation_logs"])
    valid_sales_df = val_result["valid_df"]

    # 4. Transformation Phase
    transformer = DataTransformer()
    transform_result = transformer.transform(valid_sales_df, api_result["data"])
    processed_df = transform_result["processed_df"]

    # 5. Loading Phase
    loaded_count = loader.load_processed_data(run_id, processed_df)

    # Finalize execution tracking
    loader.update_pipeline_run_status(
        run_id=run_id,
        status="SUCCESS",
        extracted_count=total_extracted,
        loaded_count=loaded_count
    )

    logger.info("=== ETL Analytics Pipeline Execution Completed Successfully ===")
    
    return {
        "status": "SUCCESS",
        "run_id": run_id,
        "extracted_records": total_extracted,
        "loaded_records": loaded_count,
        "validation_summary": {
            "total_input_rows": val_result["total_processed"],
            "valid_rows": val_result["total_valid"],
            "failed_rows": val_result["total_failed"]
        },
        "metrics": transform_result["metrics"]
    }
