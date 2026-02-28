import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

class Config:
    # API Settings
    API_URL = os.getenv("COINGECKO_API_URL", "https://api.coingecko.com/api/v3")
    CRYPTO_SYMBOLS = os.getenv("CRYPTO_SYMBOLS", "bitcoin,ethereum,solana,cardano,ripple").split(",")
    TARGET_CURRENCY = os.getenv("TARGET_CURRENCY", "usd")
    
    # API Robustness Settings
    API_RETRY_ATTEMPTS = int(os.getenv("API_RETRY_ATTEMPTS", "3"))
    API_TIMEOUT = int(os.getenv("API_TIMEOUT", "10"))
    API_JITTER_MAX_SECONDS = int(os.getenv("API_JITTER_MAX_SECONDS", "2"))
    
    # Directory Settings
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    LOG_DIR = os.path.join(BASE_DIR, "logs")
    DATA_DIR = os.path.join(BASE_DIR, "data", "raw")
    
    # Database Settings - Default to SQLite for zero-setup
    USE_SQLITE = os.getenv("USE_SQLITE", "true").lower() in ("true", "1", "t")
    
    if USE_SQLITE:
        # Create data dir if it doesn't exist to store the SQLite DB
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'data', 'crypto_analytics.db')}"
    else:
        DB_HOST = os.getenv("DB_HOST", "localhost")
        DB_PORT = os.getenv("DB_PORT", "5432")
        DB_USER = os.getenv("DB_USER", "postgres")
        DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
        DB_NAME = os.getenv("DB_NAME", "crypto_analytics")
        DATABASE_URI = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    # Application Settings
    ETL_INTERVAL_MINUTES = int(os.getenv("ETL_INTERVAL_MINUTES", "5"))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # Dashboard Settings
    TOP_N_DEFAULT = int(os.getenv("TOP_N_DEFAULT", "5"))
    DASHBOARD_DEFAULT_REFRESH_SEC = int(os.getenv("DASHBOARD_DEFAULT_REFRESH_SEC", "60"))
    
    # UI Theme Settings (Hackathon - Simple Binance Edition)
    THEME_COLORS = {
        "primary": "#FCD535",    # Binance Gold
        "secondary": "#929aa5",  # Binance Gray (Muted Text)
        "success": "#0ECB81",    # Binance Green
        "warning": "#FCD535",    # Gold
        "danger": "#F6465D",     # Binance Red
        "background": "#181a20", # Authentic Binance Dark
        "card_bg": "#1e2329"     # Binance Component BG
    }
    
    LIGHT_THEME_COLORS = {
        "primary": "#c2a000",    # Darker Gold for visibility
        "secondary": "#008899",  # Darker Cyan
        "success": "#03A66D",    # Darker Green
        "warning": "#c2a000",    # Gold
        "danger": "#d93044",     # Soft Red
        "background": "#f0f2f5", # Light Grayish White
        "card_bg": "rgba(255, 255, 255, 0.9)",
        "text": "#1e2329",       # Deep Charcoal
        "text_secondary": "#5e6673"
    }
    GOOGLE_FONT = "Outfit" # Modern, geometric fintech font
    
    @classmethod
    def get_logger(cls, name):
        """Configure and return a standard logger."""
        if not os.path.exists(cls.LOG_DIR):
            os.makedirs(cls.LOG_DIR)
            
        logger = logging.getLogger(name)
        
        # Only add handlers if they haven't been added yet
        if not logger.handlers:
            logger.setLevel(cls.LOG_LEVEL)
            
            # Formatter
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            
            # File Handler
            file_handler = logging.FileHandler(os.path.join(cls.LOG_DIR, f"{name}.log"))
            file_handler.setFormatter(formatter)
            
            # Console Handler
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)
            
        return logger

config = Config()
