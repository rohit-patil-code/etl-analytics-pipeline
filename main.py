import argparse
import time
import schedule
import sys
from config.settings import SCHEDULE_INTERVAL_MINUTES
from utils.runner import run_etl_pipeline
from utils.logger import logger

def scheduled_job():
    logger.info("Triggering scheduled ETL pipeline run...")
    run_etl_pipeline()

def print_banner():
    banner = """
====================================================================
      ETL Analytics Pipeline with Tableau Dashboard Demo
====================================================================
Options:
  --run        : Execute the ETL data pipeline immediately
  --schedule   : Run the pipeline continuously on a scheduled loop
====================================================================
    """
    print(banner)

def main():
    parser = argparse.ArgumentParser(description="ETL Analytics Pipeline Entrypoint")
    parser.add_argument("--run", action="store_true", help="Run the ETL pipeline once immediately")
    parser.add_argument("--schedule", action="store_true", help="Run the ETL pipeline on a scheduled timer loop")
    
    args = parser.add_argument_group()
    # Parse arguments safely
    parsed_args, _ = parser.parse_known_args()

    print_banner()

    if parsed_args.schedule:
        logger.info(f"Initializing Scheduler. Loop interval: every {SCHEDULE_INTERVAL_MINUTES} minutes.")
        schedule.every(SCHEDULE_INTERVAL_MINUTES).minutes.do(scheduled_job)
        
        # Execute immediately on start
        scheduled_job()

        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Gracefully terminating scheduled execution loop.")
            sys.exit(0)
    else:
        # Default behavior: run once immediately
        logger.info("Executing standard single pipeline run...")
        result = run_etl_pipeline()
        if result["status"] == "SUCCESS":
            logger.info(f"Success! Run ID: {result.get('run_id')}. Total records loaded: {result.get('loaded_records')}")
        else:
            logger.error(f"Pipeline finished with failure status: {result.get('error')}")

if __name__ == "__main__":
    main()
