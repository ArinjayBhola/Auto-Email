import os
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL")
DB_NAME = os.getenv("DB_NAME", "outreach_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

# Gemini configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# SMTP configuration
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SENDER_EMAIL = os.getenv("SENDER_EMAIL", SMTP_USER)

# AI configuration (Ollama)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
AI_PROVIDER = os.getenv("AI_PROVIDER", "GEMINI").upper() # Default to GEMINI

# General settings
SHEET_URL = os.getenv("SHEET_URL")
RATE_LIMIT_DELAY = int(os.getenv("RATE_LIMIT_DELAY", "300"))  # Seconds between emails
MAX_SCRAPE_LENGTH = int(os.getenv("MAX_SCRAPE_LENGTH", "10000"))
RESUME_CONTEXT = os.getenv("RESUME_CONTEXT", "Professional interested in software engineering roles.")
USER_ID = os.getenv("USER_ID")
