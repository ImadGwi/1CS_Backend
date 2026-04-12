from typing import List
from pydantic_settings import BaseSettings
from pydantic import SecretStr


class Settings(BaseSettings):

    # --- Project ---
    PROJECT_NAME: str
    PROJECT_VERSION: str
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    API_PREFIX: str = "/api"

    # --- Server ---
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # --- Database ---
    DATABASE_URL: str

    # --- Security ---
    SECRET_KEY: SecretStr
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    REFRESH_TOKEN_SECRET_KEY: SecretStr

    # --- Password Hashing ---
    HASH_SCHEME: str = "bcrypt"
    BCRYPT_ROUNDS: int = 12

    # --- CORS ---
    BACKEND_CORS_ORIGINS: str = ""

    # --- Logging ---
    LOG_LEVEL: str = "INFO"

    # --- Redis ---
    REDIS_URL: str
    CACHE_TTL: int = 3600

    # --- Gmail SMTP ---
    GMAIL_USER: str
    GMAIL_APP_PASSWORD: SecretStr

    # --- OTP ---
    OTP_EXPIRE_MINUTES: int = 10
    RESET_TOKEN_EXPIRE_MINUTES: int = 15

   # --- Cloudinary ---
    # CLOUDINARY_CLOUD_NAME: str
    # CLOUDINARY_API_KEY: str
    # CLOUDINARY_API_SECRET: str

    CLOUDINARY_URL: str

    # --- Message Encryption ---
    MSG_ENCRYPT_KEY: SecretStr

    # ---------------------------------
    # Computed Property (clean & safe)
    # ---------------------------------
    @property
    def cors_origins(self) -> List[str]:
        if not self.BACKEND_CORS_ORIGINS:
            return []
        return [origin.strip() for origin in self.BACKEND_CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


settings = Settings()
