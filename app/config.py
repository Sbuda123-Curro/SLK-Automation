from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Tender Automation SA"
    DATABASE_URL: str
    REDIS_URL: str
    OPENAI_API_KEY: str
    SENDGRID_API_KEY: str = ""
    FROM_EMAIL: str = "alerts@example.com"
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080
    TENANT_MODE: str = "api_key"

    class Config:
        env_file = ".env"

settings = Settings()