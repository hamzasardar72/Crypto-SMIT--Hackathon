import os
import sys
import time

# Adding root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import Config
from etl.extract import extract_crypto_data
from etl.transform import transform_crypto_data
from etl.load import load_crypto_data

logger = Config.get_logger("etl_pipeline")

def run_pipeline():
    """
    Executes the robust ETL pipeline: Extract -> Transform -> Load
    """
    start_time = time.time()
    logger.info("--- Starting Robust ETL Pipeline Run ---")
    
    try:
        # Step 1: Extract
        raw_data, extracted_at = extract_crypto_data()
        
        if not raw_data or not extracted_at:
            logger.error("ETL Pipeline aborted at EXTRACT stage.")
            return False
            
        # Step 2: Transform
        transformed_df = transform_crypto_data(raw_data, extracted_at)
        
        if transformed_df is None or transformed_df.empty:
            logger.error("ETL Pipeline aborted at TRANSFORM stage.")
            return False
            
        # Step 3: Load
        success = load_crypto_data(transformed_df)
        if not success:
            logger.error("ETL Pipeline aborted at LOAD stage.")
            return False
            
        duration = time.time() - start_time
        logger.info(f"--- Robust ETL Pipeline completed successfully in {duration:.2f} seconds ---")
        return True
        
    except Exception as e:
        logger.error(f"Critical error in robust ETL pipeline: {e}")
        return False

if __name__ == "__main__":
    run_pipeline()
