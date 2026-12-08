import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


class Settings:
    gemini_api_key = os.getenv("GEMINI_API_KEY", "")
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    gemini_max_retries = int(os.getenv("GEMINI_MAX_RETRIES", "3"))
    gemini_verify_enabled = os.getenv("GEMINI_VERIFY_ENABLED", "true").lower() in {"1", "true", "yes", "on"}

    # Data.gov.in keys are free to request, but API calls need a resource ID too.
    data_gov_in_api_key = os.getenv("DATA_GOV_IN_API_KEY", "")
    education_resource_id = os.getenv("EDUCATION_RESOURCE_ID", "")
    transport_resource_id = os.getenv("TRANSPORT_RESOURCE_ID", "")
    civic_resource_id = os.getenv("CIVIC_RESOURCE_ID", "")
    general_resource_id = os.getenv("GENERAL_RESOURCE_ID", "")

    # Optional direct REST endpoints. Configure only endpoints whose API terms
    # permit your use. These may be no-auth APIs or API Setu provider endpoints.
    education_api_url = os.getenv("EDUCATION_API_URL", "")
    transport_api_url = os.getenv("TRANSPORT_API_URL", "")
    civic_api_url = os.getenv("CIVIC_API_URL", "")
    general_api_url = os.getenv("GENERAL_API_URL", "")
    education_api_key = os.getenv("EDUCATION_API_KEY", "")
    transport_api_key = os.getenv("TRANSPORT_API_KEY", "")
    civic_api_key = os.getenv("CIVIC_API_KEY", "")
    general_api_key = os.getenv("GENERAL_API_KEY", "")
    api_query_parameter = os.getenv("PUBLIC_API_QUERY_PARAMETER", "q")

    tavily_api_key = os.getenv("TAVILY_API_KEY", "")
    api_base_url = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
    data_dir = ROOT / "data"
    storage_dir = ROOT / "storage"
    log_dir = ROOT / "logs"

    ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    ollama_model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
    ollama_timeout = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "180"))


settings = Settings()
