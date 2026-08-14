"""
Configuration settings for AI-BI Platform.
"""

import os
from pathlib import Path
from typing import Optional

BASE_DIR = Path(__file__).parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"
DOCUMENTS_DIR = DATA_DIR / "documents"

LOGS_DIR = BASE_DIR / "logs"

OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

CHUNK_SIZE: int = 1000
CHUNK_OVERLAP: int = 200
EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"

DASHBOARD_TITLE: str = "AI-Powered Business Intelligence Platform"
DASHBOARD_LAYOUT: str = "wide"

SALES_DATA_FILE: str = str(RAW_DATA_DIR / "sales_data.csv")
SAMPLE_DATA_SIZE: int = 1000

LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT: str = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

APP_NAME: str = "AI-BI Platform"
APP_VERSION: str = "1.0.0"
DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
