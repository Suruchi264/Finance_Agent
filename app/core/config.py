from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "finance-agent-aml-news-poc"
    environment: str = "local"

    # If you later want LLM summaries, set OPENAI_API_KEY in .env
    openai_api_key: str | None = None

    class Config:
        env_file = ".env"


settings = Settings()
