import os
from pydantic import BaseModel

class Settings(BaseModel):
    app_name: str = "E-Commerce Platform API"
    secret_key: str = os.getenv("SECRET_KEY", "change-this-in-prod")
    algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    database_url: str = os.getenv("DATABASE_URL", "sqlite:////workspace/backend/data/app.db")
    cors_origins: list[str] = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",")]

settings = Settings()