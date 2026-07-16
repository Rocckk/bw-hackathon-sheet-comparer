import os
from pathlib import Path
from pydantic_settings import BaseSettings

# Get absolute path to .env file (in backend/ directory)
env_file = Path(__file__).parent.parent / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    environment: str = "development"
    backend_url: str = "http://localhost:8000"
    frontend_url: str = "http://localhost:3000"

    # API Keys
    coralogix_api_key: str = ""
    gcp_vertex_service_account_key: str = ""
    google_gemini2_flash_model_api_key: str = ""

    # File Upload Configuration
    max_file_size_mb: int = 10
    temp_upload_dir: str = "/tmp/hackathon_comparer"

    # Processing Configuration
    diff_max_rows: int = 10000

    class Config:
        env_file = str(env_file)
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()
