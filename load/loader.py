import pandas as pd
from datetime import datetime
from typing import List, Dict, Any
from utils.db import SessionLocal, PipelineRun, RawData, ProcessedData, ValidationLog
from utils.logger import logger

class DataLoader:
    def create_pipeline_run(self) -> int:
        """
        Initializes a new PipelineRun tracking record in the database.
        Returns the run_id.
        """
        if not SessionLocal:
            logger.warning("Database session unavailable. Running pipeline in file-only mode.")
            return 9999  # Fallback dummy run_id for file mode

        session = SessionLocal()
        try:
            run_record = PipelineRun(status="RUNNING")
            session.add(run_record)
            session.commit()
            session.refresh(run_record)
            run_id = run_record.run_id
            logger.info(f"Initialized Database PipelineRun tracking record with run_id: {run_id}")
            return run_id
        except Exception as e:
            logger.error(f"Failed to create PipelineRun record: {e}")
            session.rollback()
            return 9999
        finally:
            session.close()

    def load_raw_data(self, run_id: int, source: str, payload: str):
        """
        Saves raw payloads into the raw_data table for end-to-end lineage auditing.
        """
        if not SessionLocal or run_id == 9999:
            return

        session = SessionLocal()
        try:
            raw_record = RawData(run_id=run_id, source=source, payload=payload)
            session.add(raw_record)
            session.commit()
            logger.info(f"Logged raw data source '{source}' into database audit table.")
        except Exception as e:
            logger.error(f"Failed to insert raw data record: {e}")
            session.rollback()
        finally:
            session.close()

    def load_validation_logs(self, run_id: int, logs: List[Dict[str, Any]]):
        """
        Bulk inserts anomaly and validation failure records into validation_logs table.
        """
        if not SessionLocal or run_id == 9999 or not logs:
            return

        session = SessionLocal()
        try:
            records = [
                ValidationLog(
                    run_id=run_id,
                    record_identifier=log.get("record_identifier"),
                    error_type=log.get("error_type"),
                    error_details=log.get("error_details")
                )
                for log in logs
            ]
            session.bulk_save_objects(records)
            session.commit()
            logger.info(f"Inserted {len(logs)} error/validation logs into database.")
        except Exception as e:
            logger.error(f"Failed to bulk insert validation logs: {e}")
            session.rollback()
        finally:
            session.close()

    def load_processed_data(self, run_id: int, df: pd.DataFrame) -> int:
        """
        Bulk saves clean analytical records into the processed_data PostgreSQL table.
        Returns the number of records loaded successfully.
        """
        if df.empty:
            logger.warning("Processed DataFrame is empty. Skipping database loading.")
            return 0

        if not SessionLocal or run_id == 9999:
            logger.info("Database unavailable. Data relies entirely on exported CSV outputs.")
            return len(df)

        session = SessionLocal()
        try:
            records = [
                ProcessedData(
                    run_id=run_id,
                    transaction_id=str(row["transaction_id"]),
                    product_id=int(row["product_id"]),
                    product_title=str(row.get("product_title", "")),
                    product_category=str(row.get("product_category", "")),
                    price=float(row["price"]),
                    quantity=int(row["quantity"]),
                    total_amount=float(row["total_amount"]),
                    transaction_date=str(row["transaction_date"])
                )
                for _, row in df.iterrows()
            ]
            session.bulk_save_objects(records)
            session.commit()
            loaded_count = len(records)
            logger.info(f"Successfully loaded {loaded_count} analytical records into PostgreSQL.")
            return loaded_count
        except Exception as e:
            logger.error(f"Failed to load processed data into DB: {e}")
            session.rollback()
            return 0
        finally:
            session.close()

    def update_pipeline_run_status(self, run_id: int, status: str, extracted_count: int, loaded_count: int, error_msg: str = None):
        """
        Updates finalized state of the ETL execution lifecycle.
        """
        if not SessionLocal or run_id == 9999:
            return

        session = SessionLocal()
        try:
            run_record = session.query(PipelineRun).filter_by(run_id=run_id).first()
            if run_record:
                run_record.status = status
                run_record.end_time = datetime.utcnow()
                run_record.records_extracted = extracted_count
                run_record.records_loaded = loaded_count
                if error_msg:
                    run_record.error_message = error_msg
                session.commit()
                logger.info(f"PipelineRun {run_id} status transitioned to {status}.")
        except Exception as e:
            logger.error(f"Failed to update PipelineRun status: {e}")
            session.rollback()
        finally:
            session.close()
