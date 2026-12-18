from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "NEXORA"
    debug: bool = False
    database_url: str
    gemini_api_key: str
    gemini_model: str = "gemini-2.5-flash"
    hindsight_api_key: str
    hindsight_base_url: str = "https://api.hindsight.ai"
    hindsight_bank_id: str = "nexora-support"
    frontend_origins: str = "http://localhost:5500"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.frontend_origins.split(",") if origin.strip()]

settings = Settings()
