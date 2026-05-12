import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

# Base Project Directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database Configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "etl_analytics")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

# Construct SQLAlchemy Database URI
DATABASE_URI = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# REST API Extraction Config
PRODUCT_API_URL = os.getenv("PRODUCT_API_URL", "https://fakestoreapi.com/products")
API_TIMEOUT = int(os.getenv("API_TIMEOUT_SECONDS", 10))
API_MAX_RETRIES = int(os.getenv("API_MAX_RETRIES", 3))
API_BACKOFF_FACTOR = float(os.getenv("API_BACKOFF_FACTOR", 1.0))

# File Paths
RAW_DATA_DIR = BASE_DIR / os.getenv("RAW_DATA_DIR", "data/raw")
PROCESSED_DATA_DIR = BASE_DIR / os.getenv("PROCESSED_DATA_DIR", "data/processed")
EXPORT_DATA_DIR = BASE_DIR / os.getenv("EXPORT_DATA_DIR", "data/exports")
LOG_FILE_PATH = BASE_DIR / os.getenv("LOG_FILE_PATH", "etl_pipeline.log")

# Ensure necessary directories exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Scheduler
SCHEDULE_INTERVAL_MINUTES = int(os.getenv("SCHEDULE_INTERVAL_MINUTES", 60))

# Flask API Configuration
FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
FLASK_ENV = os.getenv("FLASK_ENV", "development")
