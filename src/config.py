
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

# Get API key from local environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Get API key from Streamlit Cloud Secrets
if not OPENAI_API_KEY and st is not None:
    try:
        OPENAI_API_KEY = st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass

# Validate API key
if not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY not found. "
        "Add it to .env or Streamlit Cloud Secrets."
    )

# OpenRouter configuration
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# AI model
DEFAULT_MODEL = "meta/muse-ember-1.1:free"

# ChromaDB configuration
CHROMA_DB_PATH = str(BASE_DIR / "chroma_db")
COLLECTION_NAME = "sports_history"

# Retrieval configuration
DEFAULT_RESULTS = 3
