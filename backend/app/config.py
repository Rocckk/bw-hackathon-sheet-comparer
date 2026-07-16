import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    environment: str = os.getenv("ENVIRONMENT", "development")
    backend_url: str = os.getenv("BACKEND_URL", "http://localhost:8000")
    frontend_url: str = os.getenv("FRONTEND_URL", "http://localhost:3000")

    # API Keys
    coralogix_api_key: str = os.getenv("CORALOGIX_API_KEY", "")
    gcp_vertex_service_account_key: str = os.getenv("GCP_VERTEX_SERVICE_ACCOUNT_KEY", "")
    google_gemini2_flash_model_api_key: str = os.getenv("GOOGLE_GEMINI2_FLASH_MODEL_API_KEY", "")

    # File Upload Configuration
    max_file_size_mb: int = 10
    temp_upload_dir: str = "/tmp/hackathon_comparer"

    # Processing Configuration
    diff_max_rows: int = 10000

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
