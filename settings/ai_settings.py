from pydantic_settings import BaseSettings


class AISettings(BaseSettings):
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    model_config = {
        "env_file": ".env",
        "extra": "ignore",
    }


ai_settings = AISettings()
