import pandas as pd
from sqlalchemy import text
from datetime import datetime, timedelta, timezone
import os
import sys

# Adding root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.database import engine
from config.config import Config

logger = Config.get_logger("analysis")

# Base CTE to get the most recent record for each coin
# Using standard ANSI SQL (GROUP BY + JOIN) for cross-compatibility (SQLite & PostgreSQL)
LATEST_DATA_CTE = """
    WITH latest_data AS (
        SELECT m.*
        FROM crypto_market m
        INNER JOIN (
            SELECT coin_id, MAX(extracted_at) as max_extracted
            FROM crypto_market
            GROUP BY coin_id
        ) latest ON m.coin_id = latest.coin_id AND m.extracted_at = latest.max_extracted
    )
"""

def get_all_latest_data():
    """
    Fetches the latest data for all tracked coins.
    Returns a clean pandas DataFrame.
    """
    try:
        query = text(f"""
        {LATEST_DATA_CTE}
        SELECT *
        FROM latest_data
        ORDER BY market_cap DESC NULLS LAST;
        """)
        return pd.read_sql_query(query, con=engine)
    except Exception as e:
        logger.error(f"Error fetching all latest data: {e}")
        return pd.DataFrame()

def get_top_gainers(limit=5):
    try:
        query = text(f"""
        {LATEST_DATA_CTE}
        SELECT symbol, name, current_price, price_change_24h
        FROM latest_data
        WHERE price_change_24h IS NOT NULL
        ORDER BY price_change_24h DESC
        LIMIT :limit;
        """)
        return pd.read_sql_query(query, con=engine, params={"limit": limit})
    except Exception as e:
        logger.error(f"Error: {e}")
        return pd.DataFrame()

def get_top_by_market_cap(limit=5):
    try:
        query = text(f"""
        {LATEST_DATA_CTE}
        SELECT symbol, name, current_price, market_cap
        FROM latest_data
        WHERE market_cap IS NOT NULL
        ORDER BY market_cap DESC
        LIMIT :limit;
        """)
        return pd.read_sql_query(query, con=engine, params={"limit": limit})
    except Exception as e:
        return pd.DataFrame()

def get_average_coin_price():
    try:
        query = text(f"""
        {LATEST_DATA_CTE}
        SELECT AVG(current_price) as avg_price
        FROM latest_data
        WHERE current_price IS NOT NULL;
        """)
        df = pd.read_sql_query(query, con=engine)
        if not df.empty and pd.notnull(df.iloc[0]['avg_price']):
            return float(df.iloc[0]['avg_price'])
        return 0.0
    except Exception as e:
        return 0.0

def get_total_market_cap():
    try:
        query = text(f"""
        {LATEST_DATA_CTE}
        SELECT SUM(market_cap) as total_market_cap
        FROM latest_data
        WHERE market_cap IS NOT NULL;
        """)
        df = pd.read_sql_query(query, con=engine)
        if not df.empty and pd.notnull(df.iloc[0]['total_market_cap']):
            return float(df.iloc[0]['total_market_cap'])
        return 0.0
    except Exception as e:
        return 0.0

def get_most_volatile_coins(limit=5):
    try:
        query = text(f"""
        {LATEST_DATA_CTE}
        SELECT symbol, name, current_price, volatility_score
        FROM latest_data
        WHERE volatility_score IS NOT NULL
        ORDER BY volatility_score DESC
        LIMIT :limit;
        """)
        return pd.read_sql_query(query, con=engine, params={"limit": limit})
    except Exception as e:
        return pd.DataFrame()

def get_historical_data(symbol, hours=24):
    """
    Fetches historical price data for a single asset.
    Dialect-agnostic: cutoff calculated in Python.
    Fallbacks to all available data if the requested window is empty.
    """
    try:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        query = text("""
        SELECT extracted_at as timestamp, current_price, total_volume
        FROM crypto_market
        WHERE symbol = :sym
        AND extracted_at >= :cutoff
        ORDER BY extracted_at ASC
        """)
        df = pd.read_sql_query(query, con=engine, params={"sym": symbol, "cutoff": cutoff})
        
        # Fallback for fresh installs
        if df.empty:
            query_all = text("""
            SELECT extracted_at as timestamp, current_price, total_volume
            FROM crypto_market
            WHERE symbol = :sym
            ORDER BY extracted_at ASC
            LIMIT 100
            """)
            df = pd.read_sql_query(query_all, con=engine, params={"sym": symbol})
            
        return df
    except Exception as e:
        logger.error(f"Error fetching historical data for {symbol}: {e}")
        return pd.DataFrame()

def get_multi_historical_data(symbols, hours=24):
    """
    Fetches historical price data for multiple assets.
    Fallbacks to all available data if the requested window is empty.
    """
    if not symbols:
        return pd.DataFrame()
        
    try:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        query = text("""
        SELECT symbol, extracted_at as timestamp, current_price
        FROM crypto_market
        WHERE symbol IN :syms
        AND extracted_at >= :cutoff
        ORDER BY extracted_at ASC
        """)
        df = pd.read_sql_query(query, con=engine, params={"syms": tuple(symbols), "cutoff": cutoff})
        
        # Fallback for fresh installs
        if df.empty:
            query_all = text("""
            SELECT symbol, extracted_at as timestamp, current_price
            FROM crypto_market
            WHERE symbol IN :syms
            ORDER BY extracted_at ASC
            LIMIT 500
            """)
            df = pd.read_sql_query(query_all, con=engine, params={"syms": tuple(symbols)})
            
        return df
    except Exception as e:
        logger.error(f"Error fetching multi-asset historical data: {e}")
        return pd.DataFrame()
