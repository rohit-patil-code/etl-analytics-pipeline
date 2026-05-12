import os
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Union
from config.settings import RAW_DATA_DIR
from utils.logger import logger

class CSVExtractor:
    def __init__(self, file_path: Union[str, Path]):
        self.file_path = Path(file_path)

    def extract_sales_transactions(self) -> dict:
        """
        Reads sales transactions CSV file safely.
        Returns a dictionary containing 'df' (Pandas DataFrame) and 'raw_payload' (raw CSV string).
        """
        logger.info(f"Starting CSV extraction from file: {self.file_path}")
        
        if not self.file_path.exists():
            error_msg = f"CSV file not found at path: {self.file_path}"
            logger.error(error_msg)
            return {
                "status": "FAILED",
                "df": None,
                "raw_payload": error_msg,
                "error": error_msg
            }

        try:
            # Read raw string payload for DB raw_data auditing
            with open(self.file_path, "r", encoding="utf-8") as f:
                raw_payload = f.read()

            # Load into pandas DataFrame
            df = pd.read_csv(self.file_path)
            
            # Save raw backup to RAW_DATA_DIR audit folder
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%m%S")
            backup_path = RAW_DATA_DIR / f"csv_sales_backup_{timestamp}.csv"
            with open(backup_path, "w", encoding="utf-8") as f:
                f.write(raw_payload)

            logger.info(f"Successfully extracted {len(df)} rows from CSV. Backup saved to {backup_path}")
            return {
                "status": "SUCCESS",
                "df": df,
                "raw_payload": raw_payload
            }

        except Exception as e:
            logger.error(f"Failed to extract CSV data: {e}")
            return {
                "status": "FAILED",
                "df": None,
                "raw_payload": str(e),
                "error": str(e)
            }
