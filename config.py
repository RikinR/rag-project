"""
Central configuration. Paths default to the project root; override via environment variables.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

# --- Optional paths (defaults work for local clone) ---
PDF_PATH = Path(os.getenv("PDF_PATH", str(BASE_DIR / "data" / "HR-Guide-Policy.pdf")))
CHUNKS_JSON_PATH = Path(
    os.getenv("CHUNKS_JSON_PATH", str(BASE_DIR / "hr_policy_chunks.json"))
)
EMBEDDING_PATH = Path(
    os.getenv("EMBEDDING_PATH", str(BASE_DIR / "embedding.joblib"))
)

# --- Groq ---
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# --- Flask ---
FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
# Default 5001: on macOS, AirPlay Receiver often binds 5000.
FLASK_PORT = int(os.getenv("FLASK_PORT", "5001"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "true").lower() in ("1", "true", "yes")

# --- RAG ---
DEFAULT_TOP_K = int(os.getenv("RAG_TOP_K", "7"))
EMBEDDING_MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL_NAME", "sentence-transformers/all-mpnet-base-v2"
)
