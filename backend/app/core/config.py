from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://storyuser:storypass@localhost:5432/storydb"
    TEST_DATABASE_URL: str = "postgresql://storyuser:storypass@localhost:5432/storydb_test"
    
    # AI Configuration
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    LOCALAI_BASE_URL: Optional[str] = None
    OLLAMA_BASE_URL: Optional[str] = "http://localhost:11434"
    
    # AI Settings
    DEFAULT_AI_PROVIDER: str = "openai"  # openai, anthropic, localai, ollama
    AI_ENABLED: bool = True
    AI_CACHE_TTL: int = 3600  # 1 hour
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # File Storage
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # Redis (for caching and background tasks)
    REDIS_URL: str = "redis://localhost:6379"
    
    # Vector Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384
    
    # Search
    SEMANTIC_SEARCH_THRESHOLD: float = 0.7
    MAX_SEARCH_RESULTS: int = 50
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()