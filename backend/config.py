"""
Configuration settings for the FastAPI backend
"""

import os
from typing import Optional

class Settings:
    """Application settings"""
    
    # API Configuration
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    
    # External APIs
    WIKIPEDIA_API_URL: str = "https://en.wikipedia.org/api/rest_v1/page/summary"
    LLM_API_URL: str = os.getenv("LLM_API_URL", "http://localhost:8001")
    LLM_API_KEY: Optional[str] = os.getenv("LLM_API_KEY")
    
    # CORS Settings
    CORS_ORIGINS: list = [
        "http://localhost:8501",  # Streamlit default
        "http://localhost:3000",  # React dev server
        "http://frontend:8501",   # Docker service name
    ]
    
    # Timeout Settings
    WIKIPEDIA_TIMEOUT: float = 10.0
    LLM_TIMEOUT: float = 30.0
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    class Config:
        case_sensitive = True

settings = Settings()
