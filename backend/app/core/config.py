"""
Configuration settings for the Story Architect App
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # App settings
    APP_NAME: str = "Story Architect"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database settings
    DATABASE_URL: str = "postgresql://story_user:story_password@localhost:5432/story_architect"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Redis settings
    REDIS_URL: str = "redis://localhost:6379"
    
    # Security settings
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    
    # CORS settings
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # AI Provider settings
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    LOCALAI_URL: Optional[str] = None
    LOCALAI_BASE_URL: Optional[str] = None
    OLLAMA_BASE_URL: Optional[str] = None
    AI_PROVIDER: str = "openai"  # openai, anthropic, localai, ollama, none
    AI_CACHE_TTL: int = 3600  # 1 hour
    
    # File storage settings
    UPLOAD_DIR: str = "data/uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_FILE_TYPES: List[str] = ["image/jpeg", "image/png", "image/gif", "text/plain", "application/json"]
    
    # Search settings
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    VECTOR_DIMENSION: int = 384
    SIMILARITY_THRESHOLD: float = 0.7
    
    # Timeline settings
    MAX_TIMELINE_EVENTS: int = 1000
    TIMELINE_ZOOM_LEVELS: List[str] = ["year", "month", "week", "day", "hour"]
    
    # Performance settings
    CACHE_TTL: int = 3600  # 1 hour
    BATCH_SIZE: int = 100
    MAX_CONCURRENT_REQUESTS: int = 10
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)