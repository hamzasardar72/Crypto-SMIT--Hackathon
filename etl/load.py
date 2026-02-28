from sqlalchemy.orm import Session
import pandas as pd
import os
import sys

# Adding root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import Config
from database.database import SessionLocal, CryptoMarket

logger = Config.get_logger("loader")

def load_crypto_data(df: pd.DataFrame):
    """
    Loads transformed pandas DataFrame into the database.
    Dialect-agnostic (works for both SQLite & PostgreSQL)
    """
    if df is None or df.empty:
        logger.warning("No data provided for loading.")
        return False
        
    logger.info(f"Starting database load for {len(df)} records...")
    
    db: Session = SessionLocal()
    try:
        # Schema validation
        required_cols = ["coin_id", "symbol", "name", "current_price", "extracted_at"]
        for col in required_cols:
            if col not in df.columns or df[col].isnull().any():
                logger.error(f"Schema validation failed: Missing or null values in required column '{col}'.")
                return False

        # Convert DataFrame to list of dictionaries
        records = df.to_dict(orient='records')
        
        # Use session.merge() to act as an UPSERT safely for both SQLite and PostgreSQL.
        # It updates existing primary keys or inserts new ones.
        for record in records:
            market_obj = CryptoMarket(**record)
            db.merge(market_obj)
            
        db.commit()
        
        logger.info(f"Successfully loaded {len(records)} records into the database.")
        return True
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error during database load. Transaction rolled back. Error: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    pass
