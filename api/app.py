import os
import pandas as pd
from flask import Flask, jsonify, request
from config.settings import FLASK_PORT, FLASK_ENV, EXPORT_DATA_DIR
from utils.db import SessionLocal, PipelineRun, ProcessedData, ValidationLog
from utils.runner import run_etl_pipeline
from utils.logger import logger

app = Flask(__name__)

@app.route("/", methods=["GET"])
def health_check():
    """
    Root status endpoint confirming API accessibility.
    """
    return jsonify({
        "app": "ETL Analytics Pipeline API",
        "status": "online",
        "endpoints": [
            "POST /api/run-pipeline",
            "GET /api/data/processed",
            "GET /api/logs",
            "GET /api/metrics"
        ]
    }), 200


@app.route("/api/run-pipeline", methods=["POST"])
def trigger_pipeline():
    """
    Triggers execution of the complete ETL lifecycle synchronously.
    Returns structured summary results of extracted, validated, and loaded rows.
    """
    logger.info("Received API request to trigger ETL pipeline.")
    try:
        result = run_etl_pipeline()
        status_code = 200 if result["status"] == "SUCCESS" else 500
        return jsonify(result), status_code
    except Exception as e:
        logger.error(f"Unhandled pipeline failure during API invocation: {e}")
        return jsonify({
            "status": "FAILED",
            "error": str(e)
        }), 500


@app.route("/api/data/processed", methods=["GET"])
def get_processed_data():
    """
    Retrieves clean processed records. Supports limit and offset parameters.
    Falls back to reading the exported CSV file if database connectivity is offline.
    """
    limit = int(request.args.get("limit", 50))
    offset = int(request.args.get("offset", 0))

    if SessionLocal:
        session = SessionLocal()
        try:
            records = session.query(ProcessedData).order_by(ProcessedData.id.desc()).offset(offset).limit(limit).all()
            data = [
                {
                    "id": r.id,
                    "transaction_id": r.transaction_id,
                    "product_id": r.product_id,
                    "product_title": r.product_title,
                    "product_category": r.product_category,
                    "price": r.price,
                    "quantity": r.quantity,
                    "total_amount": r.total_amount,
                    "transaction_date": r.transaction_date
                }
                for r in records
            ]
            return jsonify({
                "source": "PostgreSQL Database",
                "count": len(data),
                "limit": limit,
                "offset": offset,
                "data": data
            }), 200
        except Exception as e:
            logger.warning(f"Database query failed, trying CSV fallback: {e}")
            session.rollback()
        finally:
            session.close()

    # Fallback to exported CSV file
    csv_file = EXPORT_DATA_DIR / "analytics_processed_sales.csv"
    if csv_file.exists():
        df = pd.read_csv(csv_file)
        paginated_df = df.iloc[offset : offset + limit].fillna("")
        return jsonify({
            "source": "CSV Export Fallback",
            "total_records": len(df),
            "count": len(paginated_df),
            "limit": limit,
            "offset": offset,
            "data": paginated_df.to_dict(orient="records")
        }), 200

    return jsonify({"error": "No processed data available in Database or CSV output."}), 404


@app.route("/api/logs", methods=["GET"])
def get_pipeline_logs():
    """
    Fetches historical pipeline executions and structural validation failures.
    """
    limit = int(request.args.get("limit", 20))
    
    if not SessionLocal:
        return jsonify({"error": "Database session unavailable to fetch live logs."}), 503

    session = SessionLocal()
    try:
        runs = session.query(PipelineRun).order_by(PipelineRun.run_id.desc()).limit(limit).all()
        run_data = [
            {
                "run_id": r.run_id,
                "start_time": r.start_time.strftime("%Y-%m-%d %H:%M:%S"),
                "end_time": r.end_time.strftime("%Y-%m-%d %H:%M:%S") if r.end_time else None,
                "status": r.status,
                "records_extracted": r.records_extracted,
                "records_loaded": r.records_loaded,
                "error_message": r.error_message
            }
            for r in runs
        ]

        # Fetch recent validation anomaly logs
        val_logs = session.query(ValidationLog).order_by(ValidationLog.log_id.desc()).limit(limit).all()
        validation_data = [
            {
                "log_id": v.log_id,
                "run_id": v.run_id,
                "record_identifier": v.record_identifier,
                "error_type": v.error_type,
                "error_details": v.error_details,
                "created_at": v.created_at.strftime("%Y-%m-%d %H:%M:%S")
            }
            for v in val_logs
        ]

        return jsonify({
            "recent_pipeline_runs": run_data,
            "validation_failures": validation_data
        }), 200
    except Exception as e:
        logger.error(f"Failed to query database logs: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        session.close()


@app.route("/api/metrics", methods=["GET"])
def get_metrics_summary():
    """
    Provides pre-aggregated summary reports directly from the CSV metrics output.
    """
    summary_csv = EXPORT_DATA_DIR / "category_revenue_summary.csv"
    if summary_csv.exists():
        df = pd.read_csv(summary_csv)
        total_revenue = df["total_amount"].sum()
        return jsonify({
            "total_revenue": float(total_revenue),
            "category_breakdown": df.to_dict(orient="records")
        }), 200
        
    return jsonify({"error": "Metrics summary file not generated yet."}), 404


if __name__ == "__main__":
    logger.info(f"Booting Flask API server on port {FLASK_PORT}...")
    app.run(host="0.0.0.0", port=FLASK_PORT, debug=(FLASK_ENV == "development"))
