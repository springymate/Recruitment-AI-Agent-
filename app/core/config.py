"""
Configuration settings for the application
"""
import os
from typing import List, Optional


class Settings:
    """Application settings"""
    
    def __init__(self):
        # Application
        self.app_name: str = "Recruitment AI Agent"
        self.app_version: str = "1.0.0"
        self.debug: bool = os.getenv("DEBUG", "False").lower() == "true"
        self.host: str = os.getenv("HOST", "0.0.0.0")
        self.port: int = int(os.getenv("PORT", "8000"))
        
        # OpenAI Configuration
        self.openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
        self.ai_model: str = os.getenv("AI_MODEL", "gpt-4o-mini")
        self.ai_max_tokens: int = int(os.getenv("AI_MAX_TOKENS", "2000"))
        self.ai_temperature: float = float(os.getenv("AI_TEMPERATURE", "0.7"))
        
        # File Upload Configuration
        self.max_file_size_mb: int = int(os.getenv("MAX_FILE_SIZE_MB", "5"))
        self.max_resumes_count: int = int(os.getenv("MAX_RESUMES_COUNT", "10"))
        
        # Temporary Storage
        self.temp_storage_path: str = os.getenv("TEMP_STORAGE_PATH", "./temp_storage")
        self.upload_path: str = os.getenv("UPLOAD_PATH", "./temp_storage/uploads")
        self.processed_path: str = os.getenv("PROCESSED_PATH", "./temp_storage/processed")
        
        # Security
        self.secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    
    @property
    def allowed_file_types(self) -> List[str]:
        """Allowed file types for uploads"""
        return ["pdf", "doc", "docx"]
    
    @property
    def cors_origins(self) -> List[str]:
        """CORS allowed origins"""
        return [
            "http://localhost:3000",
            "http://127.0.0.1:8000",
            "http://localhost:8000"
        ]


# Global settings instance
settings = Settings()
