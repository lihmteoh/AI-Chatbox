from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    MODEL: str = "gpt-4o-mini"  # cheaper but excellent

    class Config:
        env_file = ".env"

settings = Settings()
