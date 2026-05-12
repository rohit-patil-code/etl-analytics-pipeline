from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import declarative_base, sessionmaker, scoped_session
from config.settings import DATABASE_URI
from utils.logger import logger

# Initialize Database Engine
try:
    engine = create_engine(DATABASE_URI, echo=False, pool_pre_ping=True)
    session_factory = sessionmaker(bind=engine)
    SessionLocal = scoped_session(session_factory)
except Exception as e:
    logger.error(f"Failed to initialize database engine: {e}")
    engine = None
    SessionLocal = None

Base = declarative_base()

class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    run_id = Column(Integer, primary_key=True, autoincrement=True)
    start_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    end_time = Column(DateTime, nullable=True)
    status = Column(String(50), default="RUNNING", nullable=False)
    records_extracted = Column(Integer, default=0)
    records_loaded = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)


class RawData(Base):
    __tablename__ = "raw_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(Integer, ForeignKey("pipeline_runs.run_id", ondelete="CASCADE"), nullable=False)
    source = Column(String(100), nullable=False)
    payload = Column(Text, nullable=False)  # Store JSON dump or row dictionary dump
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class ProcessedData(Base):
    __tablename__ = "processed_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(Integer, ForeignKey("pipeline_runs.run_id", ondelete="CASCADE"), nullable=False)
    transaction_id = Column(String(100), nullable=False, index=True)
    product_id = Column(Integer, nullable=False)
    product_title = Column(String(255), nullable=True)
    product_category = Column(String(100), nullable=True)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    total_amount = Column(Float, nullable=False)
    transaction_date = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class ValidationLog(Base):
    __tablename__ = "validation_logs"

    log_id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(Integer, ForeignKey("pipeline_runs.run_id", ondelete="CASCADE"), nullable=False)
    record_identifier = Column(String(100), nullable=True)
    error_type = Column(String(100), nullable=False)
    error_details = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


def get_db_session():
    """
    Generator function to provide a transactional database session safely.
    """
    if not SessionLocal:
        raise ConnectionError("Database session could not be established.")
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def init_db():
    """
    Creates all defined database tables using SQLAlchemy metadata.
    """
    if engine:
        logger.info("Initializing database schemas...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database schemas initialized successfully.")
    else:
        logger.error("Engine uninitialized. Cannot create tables.")
