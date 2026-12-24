import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

CODA_API_TOKEN = os.getenv("CODA_API_TOKEN")
CODA_BASE_URL = os.getenv("CODA_BASE_URL", "https://coda.io/apis/v1")
SCAN_INTERVAL_SECONDS = int(os.getenv("SCAN_INTERVAL_SECONDS", 60))  # in seconds
UNUSED_DOCUMENT_DAYS = int(os.getenv("UNUSED_DOCUMENT_DAYS", 30))  # in days

if not CODA_API_TOKEN:
    raise ValueError("CODA_API_TOKEN is not set in the environment variables.")


