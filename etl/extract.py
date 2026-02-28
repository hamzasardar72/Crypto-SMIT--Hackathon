import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import json
import os
import sys
from datetime import datetime, timezone

# Adding root directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import Config

logger = Config.get_logger("extractor")

def get_requests_session():
    """Configures a requests session with exponential backoff retry logic."""
    session = requests.Session()
    import random
    class JitterRetry(Retry):
        def get_backoff_time(self):
            # Log the API_RETRY event in structured JSON
            logger.warning(json.dumps({
                "event": "API_RETRY",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }))
            # Add random jitter between 0 and API_JITTER_MAX_SECONDS to the exponential backoff
            base_backoff = super().get_backoff_time()
            jitter = random.uniform(0, Config.API_JITTER_MAX_SECONDS)
            return base_backoff + jitter

    # Retry on 429 (Too Many Requests) and 5xx server errors
    retry_strategy = JitterRetry(
        total=Config.API_RETRY_ATTEMPTS,
        backoff_factor=2,  # Exponential backoff (2s, 4s, 8s, 16s...)
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session

def extract_crypto_data():
    """
    Extracts real-time cryptocurrency data from CoinGecko API with retries and rate limiting.
    Returns raw JSON data and the extraction timestamp.
    """
    logger.info("Starting data extraction from CoinGecko API...")
    symbols = ",".join(Config.CRYPTO_SYMBOLS)
    currency = Config.TARGET_CURRENCY
    
    url = f"{Config.API_URL}/coins/markets"
    params = {
        "vs_currency": currency,
        "ids": symbols,
        "order": "market_cap_desc",
        "per_page": 100,
        "page": 1,
        "sparkline": "false"
    }

    session = get_requests_session()
    
    try:
        response = session.get(url, params=params, timeout=Config.API_TIMEOUT)
        # Validate HTTP response
        response.raise_for_status()
        
        data = response.json()
        extracted_at = datetime.now(timezone.utc)
        
        if not data:
            logger.warning("CoinGecko API returned an empty list.")
            return None, None
            
        # Save raw data snapshot
        timestamp_str = extracted_at.strftime("%Y%m%d_%H%M%S")
        raw_file_name = f"snapshot_{timestamp_str}.json"
        
        if not os.path.exists(Config.DATA_DIR):
            os.makedirs(Config.DATA_DIR)
            
        raw_file_path = os.path.join(Config.DATA_DIR, raw_file_name)
        with open(raw_file_path, 'w') as f:
            json.dump(data, f)
            
        logger.info(f"Successfully extracted {len(data)} records. Raw snapshot saved to {raw_file_path}.")
        return data, extracted_at
        
    except requests.exceptions.HTTPError as errh:
        logger.error(f"HTTP Error: {errh}")
    except requests.exceptions.ConnectionError as errc:
        logger.error(f"Connection Error: {errc}")
    except requests.exceptions.Timeout as errt:
        logger.error(f"Timeout Error: {errt}")
    except requests.exceptions.RequestException as err:
        logger.error(f"Request Exception: {err}")
        
    return None, None

if __name__ == "__main__":
    extract_crypto_data()
