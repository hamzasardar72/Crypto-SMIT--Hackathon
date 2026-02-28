import pandas as pd
import os
import sys

# Adding root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import Config

logger = Config.get_logger("transformer")

def transform_crypto_data(raw_data, extracted_at):
    """
    Transforms raw JSON data from CoinGecko into a pandas DataFrame.
    Implements null value removal, normalization, type conversions, and feature engineering.
    """
    if not raw_data:
        logger.warning("No raw data provided for transformation.")
        return None
        
    logger.info(f"Starting transformation for {len(raw_data)} records...")
    
    try:
        # Load raw data into DataFrame
        df = pd.DataFrame(raw_data)
        
        # Select required columns and normalize names to match DB
        column_mapping = {
            'id': 'coin_id',
            'symbol': 'symbol',
            'name': 'name',
            'current_price': 'current_price',
            'market_cap': 'market_cap',
            'total_volume': 'total_volume',
            'price_change_24h': 'price_change_24h',
            'market_cap_rank': 'market_cap_rank'
        }
        
        # Ensure all columns to map exist in raw data
        existing_cols = {raw_col: db_col for raw_col, db_col in column_mapping.items() if raw_col in df.columns}
        
        if 'id' not in existing_cols or 'current_price' not in existing_cols:
             logger.error("Essential columns (id, current_price) missing from raw data.")
             return None
             
        df = df[list(existing_cols.keys())]
        df = df.rename(columns=existing_cols)
        
        # Safely remove null values for critical columns
        df = df.dropna(subset=['coin_id', 'symbol', 'name', 'current_price'])
        
        # Convert numeric fields properly
        numeric_cols = ['current_price', 'market_cap', 'total_volume', 'price_change_24h']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
                
        if 'market_cap_rank' in df.columns:
             df['market_cap_rank'] = pd.to_numeric(df['market_cap_rank'], errors='coerce').fillna(99999).astype(int)
        else:
             df['market_cap_rank'] = 99999
             
        # Feature Engineering: volatility_score = abs(price_change_24h) * total_volume
        if 'price_change_24h' in df.columns and 'total_volume' in df.columns:
            df['volatility_score'] = df['price_change_24h'].abs() * df['total_volume']
        else:
            df['volatility_score'] = 0.0
            
        # Add extracted_at timestamp dynamically
        df['extracted_at'] = extracted_at
        
        logger.info(f"Transformation complete. {len(df)} records ready for loading.")
        return df
        
    except Exception as e:
        logger.error(f"Error during transformation: {e}")
        return None

if __name__ == "__main__":
    pass
