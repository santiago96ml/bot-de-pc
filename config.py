import os
from dotenv import load_dotenv

load_dotenv()

LI_AT_COOKIE = os.environ.get("LI_AT_COOKIE")
LI_AT_COOKIE_PERSONAL = os.environ.get("LI_AT_COOKIE_PERSONAL")
LI_AT_COOKIE = os.environ.get("LI_AT_COOKIE")
LI_AT_COOKIE_PERSONAL = os.environ.get("LI_AT_COOKIE_PERSONAL")
LI_AT_COOKIE_COMPANY = os.environ.get("LI_AT_COOKIE_COMPANY")

AIRTABLE_COOKIE_PERSONAL = os.environ.get("AIRTABLE_COOKIE_PERSONAL")
AIRTABLE_COOKIE_COMPANY = os.environ.get("AIRTABLE_COOKIE_COMPANY")

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_MODEL = "stepfun/step-3.5-flash:free"

# Context Defaults
DEFAULT_DOC_TITLE = os.environ.get("DEFAULT_DOC_TITLE", "Nuevo Documento")
MY_NAME = os.environ.get("MY_NAME", "Usuario")
MY_ROLE = os.environ.get("MY_ROLE", "Asistente")
PREFERRED_LANGUAGE = os.environ.get("PREFERRED_LANGUAGE", "Español")

# Direct URLs
URL_GEMINI = os.environ.get("URL_GEMINI", "https://gemini.google.com/app")
URL_GOOGLE_DOCS = os.environ.get("URL_GOOGLE_DOCS", "https://docs.google.com/create")

# Automation Config
N8N_WEBHOOK_URL = os.environ.get("N8N_WEBHOOK_URL")
MEETING_LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meeting_tasks.txt")

if not LI_AT_COOKIE and not LI_AT_COOKIE_PERSONAL and not LI_AT_COOKIE_COMPANY:
    print("Warning: No LI_AT_COOKIE found in environment variables.")

if not OPENROUTER_API_KEY:
    print("Warning: OPENROUTER_API_KEY not found in environment variables.")
else:
    print(f"✅ API Key Loaded: {OPENROUTER_API_KEY[:5]}...{OPENROUTER_API_KEY[-4:]}")
    print(f"✅ Model: {OPENROUTER_MODEL}")
