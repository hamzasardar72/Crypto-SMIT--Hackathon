from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import os
import sys

# Adding the root directory to path to allow importing from config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import Config

logger = Config.get_logger("database")

# Create engine
try:
    engine = create_engine(Config.DATABASE_URI)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    logger.info("Database engine created successfully.")
except Exception as e:
    logger.error(f"Failed to create database engine: {e}")
    raise

Base = declarative_base()

class CryptoMarket(Base):
    __tablename__ = "crypto_market"

    coin_id = Column(String, primary_key=True, index=True)
    symbol = Column(String, nullable=False)
    name = Column(String, nullable=False)
    current_price = Column(Float, nullable=False)
    market_cap = Column(Float, nullable=True)
    total_volume = Column(Float, nullable=True)
    price_change_24h = Column(Float, nullable=True)
    market_cap_rank = Column(Integer, nullable=True)
    volatility_score = Column(Float, nullable=True)
    extracted_at = Column(DateTime, index=True, nullable=False)

def init_db():
    try:
        logger.info("Initializing database schema...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize database schema: {e}")
        raise

def get_db_session():
    """Generator for database sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
