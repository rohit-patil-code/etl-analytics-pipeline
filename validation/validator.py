import pandas as pd
from typing import List, Dict, Any
from utils.logger import logger

class DataValidator:
    def __init__(self):
        # Define required fields and rules
        self.required_columns = [
            "transaction_id", "product_id", "price", "quantity", "transaction_date"
        ]

    def validate_schema(self, df: pd.DataFrame) -> bool:
        """
        Validates if all required columns are present in the DataFrame.
        """
        missing_cols = [col for col in self.required_columns if col not in df.columns]
        if missing_cols:
            logger.error(f"Schema validation failed. Missing required columns: {missing_cols}")
            return False
        logger.info("Schema validation passed successfully.")
        return True

    def validate_records(self, df: pd.DataFrame) -> dict:
        """
        Validates row records to detect malformed data, negative numbers, or missing identifiers.
        Returns a dictionary containing:
        - 'valid_df': DataFrame with valid rows only.
        - 'validation_logs': List of error dicts ready for database logging.
        """
        logger.info("Starting row-level record validation...")
        validation_logs: List[Dict[str, Any]] = []
        valid_indices = []

        for index, row in df.iterrows():
            record_id = str(row.get("transaction_id", f"row_{index}"))
            is_valid = True

            # Check for missing transaction_id
            if pd.isna(row.get("transaction_id")) or str(row.get("transaction_id")).strip() == "":
                validation_logs.append({
                    "record_identifier": f"row_{index}",
                    "error_type": "MISSING_TRANSACTION_ID",
                    "error_details": "Transaction ID is null or blank."
                })
                is_valid = False

            # Check for missing or invalid product_id
            if pd.isna(row.get("product_id")) or row.get("product_id") <= 0:
                validation_logs.append({
                    "record_identifier": record_id,
                    "error_type": "INVALID_PRODUCT_ID",
                    "error_details": f"Product ID must be a positive integer. Got: {row.get('product_id')}"
                })
                is_valid = False

            # Check for invalid price
            if pd.isna(row.get("price")) or row.get("price") < 0:
                validation_logs.append({
                    "record_identifier": record_id,
                    "error_type": "NEGATIVE_OR_NULL_PRICE",
                    "error_details": f"Price cannot be negative or null. Got: {row.get('price')}"
                })
                is_valid = False

            # Check for invalid quantity
            if pd.isna(row.get("quantity")) or row.get("quantity") <= 0:
                validation_logs.append({
                    "record_identifier": record_id,
                    "error_type": "INVALID_QUANTITY",
                    "error_details": f"Quantity must be greater than zero. Got: {row.get('quantity')}"
                })
                is_valid = False

            if is_valid:
                valid_indices.append(index)

        # Filter to obtain strictly valid rows
        valid_df = df.loc[valid_indices].copy()
        
        logger.info(
            f"Validation complete. Valid records: {len(valid_df)}, "
            f"Failed records: {len(df) - len(valid_df)}"
        )
        
        return {
            "valid_df": valid_df,
            "validation_logs": validation_logs,
            "total_processed": len(df),
            "total_valid": len(valid_df),
            "total_failed": len(validation_logs)
        }
