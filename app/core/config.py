from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    DATABASE_URL: str

    OLLAMA_URL: str = "http://127.0.0.1:11434/api/generate"

    OLLAMA_MODEL: str = "llama3:latest"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()