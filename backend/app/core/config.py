from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "CodeSage AI"
    API_V1_STR: str = "/api/v1"
    
    # Database Settings
    DATABASE_URL: str = "postgresql://codesage_user:codesage_password@localhost:5432/codesage_db"
    
    # Vector DB & AI Settings
    CHROMADB_HOST: str = "localhost"
    CHROMADB_PORT: int = 8000
    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5-coder:7b"
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text"
    
    # Security Settings
    JWT_SECRET: str = "super_secret_jwt_key_change_me_in_production_123456"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Repositories Storage
    REPOS_DIR: str = "/app/repos"
    
    # Static Analyzer Configs
    CHECKSTYLE_JAR_PATH: str = "/opt/checkstyle/checkstyle.jar"

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
