"""
Configuration and paths for Twitter Gradio Scraper.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Directory paths
BASE_DIR = Path(__file__).parent
EXPORT_DIR = BASE_DIR / "exports"
STORAGE_DIR = BASE_DIR / "storage"
SESSION_PATH = STORAGE_DIR / "session.json"

# Ensure directories exist
EXPORT_DIR.mkdir(exist_ok=True)
STORAGE_DIR.mkdir(exist_ok=True)

# Server settings
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 7860

# OpenAI settings
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini-2025-08-07")
