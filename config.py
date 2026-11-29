import os
import socket
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

def is_port_open(host: str, port: int, timeout: float = 0.8) -> bool:
    """Check if database port is open and accepting connections."""
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'smart-medicine-default-secret-key-2025')
    
    # Database Settings
    DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    DB_NAME = os.getenv('DB_NAME', 'smart_medicine')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    
    # Custom DATABASE_URL override if present
    custom_db_url = os.getenv('DATABASE_URL')
    
    if custom_db_url:
        SQLALCHEMY_DATABASE_URI = custom_db_url
    else:
        # Check if MySQL server is reachable
        if is_port_open(DB_HOST, DB_PORT):
            pw_part = f":{DB_PASSWORD}" if DB_PASSWORD else ""
            SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}{pw_part}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
        else:
            # Resilient fallback to SQLite for local development & zero-config testing
            sqlite_path = BASE_DIR / "smart_medicine.db"
            SQLALCHEMY_DATABASE_URI = f"sqlite:///{sqlite_path.as_posix()}"
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Uploads
    UPLOAD_FOLDER = BASE_DIR / 'static' / 'uploads'
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024)) # 16 MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'bmp'}
    
    # Tesseract Path
    TESSERACT_PATH = os.getenv('TESSERACT_PATH', r'C:\Program Files\Tesseract-OCR\tesseract.exe')
    
    # Exactly two languages: English (en) and Tamil (ta)
    SUPPORTED_LANGUAGES = ['en', 'ta']
    DEFAULT_LANGUAGE = 'en'
    
    # CSRF
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None
