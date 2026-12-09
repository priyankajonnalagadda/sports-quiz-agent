
import os
from pathlib import Path
from dotenv import load_dotenv

try:
    import streamlit as st
except ImportError:
    st = None

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load local environment variables
load_dotenv(BASE_DIR / ".env")

# API key: local .env first, then Streamlit Cloud Secrets
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY and st is not None:
    try:
        OPENAI_API_KEY = st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass

if not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY is missing. Add it to your .env "
        "file or Streamlit Cloud Secrets."
    )

# OpenRouter API configuration
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Model configuration
DEFAULT_MODEL = "tencent/hy3"

# ChromaDB configuration
CHROMA_DB_PATH = str(BASE_DIR / "chroma_db")
COLLECTION_NAME = "sports_history"

# Retrieval configuration
DEFAULT_RESULTS = 3
