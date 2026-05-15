# config.py
# All environment variables are read here — nowhere else.
# On localhost: values come from your .env file
# On Azure:     values come from App Service > Environment Variables
# Your routes and services never import os.environ directly — they import this.

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Server
    port: int = 8000
    frontend_url: str = "http://localhost:3000"

    # Azure Document Intelligence (PDF extraction)
    azure_document_intelligence_endpoint: str = ""
    azure_document_intelligence_key: str = ""

    # Azure Blob Storage (PDF file storage)
    azure_storage_connection_string: str = ""
    azure_storage_container_name: str = "pdf-files"

    # Database
    database_url: str = "postgresql://postgres:password@localhost:5432/anchorlex"

    # Azure AD B2C
    azure_client_id: str = ""
    azure_tenant_id: str = ""
    azure_client_secret: str = ""

    # Google Calendar
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/auth/google/callback"

    # Microsoft Outlook
    microsoft_client_id: str = ""
    microsoft_client_secret: str = ""
    microsoft_redirect_uri: str = "http://localhost:8000/auth/microsoft/callback"

    class Config:
        env_file = ".env"
        extra = "ignore"


# Single instance — import this everywhere
settings = Settings()
