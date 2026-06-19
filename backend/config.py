from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    gemini_api_key: str
    chroma_host: str = "chromadb"
    chroma_port: int = 8000
    chroma_collection: str = "job_roles"
    backend_cors_origins: str = "http://localhost:3000"


settings = Settings()
