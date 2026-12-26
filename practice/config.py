"""
Environment-based project configuration.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "bizintel_ai")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_CONNECT_TIMEOUT = int(os.getenv("DB_CONNECT_TIMEOUT", "5"))
DB_STATEMENT_TIMEOUT_MS = int(os.getenv("DB_STATEMENT_TIMEOUT_MS", "15000"))
DEFAULT_ROW_LIMIT = int(os.getenv("DEFAULT_ROW_LIMIT", "500"))

DB_PROVIDER = os.getenv("DB_PROVIDER", "mysql").strip().lower()

if DB_PROVIDER not in ("mysql", "tidb"):
    raise ValueError("Unsupported DB_PROVIDER")

DB_TLS_CONFIG = {}

if DB_PROVIDER == "tidb":
    import ssl

    DB_SSL_CA = os.getenv("DB_SSL_CA") or None

    DB_TLS_CONFIG = {
        "ssl": ssl.create_default_context(cafile=DB_SSL_CA)
    }

DB_CONFIG = {
    "host": DB_HOST,
    "port": DB_PORT,
    "database": DB_NAME,
    "user": DB_USER,
    "password": DB_PASSWORD,
    "connect_timeout": DB_CONNECT_TIMEOUT,
    **DB_TLS_CONFIG,
}

DB_READ_USER = os.getenv(
    "DB_READ_USER", "bizintel_reader"
)

DB_READ_PASSWORD = os.getenv(
    "DB_READ_PASSWORD", ""
)

DB_READ_CONFIG = {
    **DB_CONFIG,
    "user": DB_READ_USER,
    "password": DB_READ_PASSWORD,
    "read_timeout": 20,
    "write_timeout": 5,
    "autocommit": False,
}

DB_HISTORY_USER = os.getenv("DB_HISTORY_USER")
DB_HISTORY_PASSWORD = os.getenv("DB_HISTORY_PASSWORD")

DB_HISTORY_CONFIG = {
    **DB_CONFIG,
    "user": DB_HISTORY_USER,
    "password": DB_HISTORY_PASSWORD,
    "autocommit": False,
}

DB_APP_USER = os.getenv("DB_APP_USER")
DB_APP_PASSWORD = os.getenv("DB_APP_PASSWORD")

DB_APP_CONFIG = {
    **DB_CONFIG,
    "user": DB_APP_USER,
    "password": DB_APP_PASSWORD,
    "autocommit": False,
}
 
# SQL safety configuration
BLOCKED_SQL_KEYWORDS = [
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE",
    "CREATE", "REPLACE", "MERGE", "GRANT", "REVOKE",
]
 
# Agent configuration
MAX_CORRECTION_ATTEMPTS = 3
MAX_MEMORY_TURNS = 10
