"""
Configuration management using Pydantic Settings.
Loads environment variables and provides a singleton settings instance.
"""

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Environment variables:
    - LLM_API_KEY: API key for LLM service (optional, uses fallback if not set)
    - LLM_API_URL: URL for LLM API endpoint (optional)
    - OUTPUT_DIR: Base directory for output files (default: ./output)
    - MANIM_QUALITY: Quality preset for Manim rendering
    - DEBUG: Enable debug logging
    """
    
    # LLM Configuration
    LLM_API_KEY: str | None = None
    LLM_API_URL: str | None = None
    
    # Output Configuration
    OUTPUT_DIR: str = "./output"
    
    # Manim Configuration
    MANIM_QUALITY: Literal["low_quality", "medium_quality", "high_quality", "production_quality"] = "medium_quality"
    
    # Application Configuration
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    
    # API Configuration
    API_TITLE: str = "Educational Animation Video Generator"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "Convert natural language descriptions into educational animation videos using Manim"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )
    
    def get_output_dir(self) -> Path:
        """Get the output directory as a Path object."""
        return Path(self.OUTPUT_DIR).resolve()
    
    def get_videos_dir(self) -> Path:
        """Get the videos output directory."""
        return self.get_output_dir() / "videos"
    
    def get_tmp_dir(self) -> Path:
        """Get the temporary files directory."""
        return self.get_output_dir() / "tmp"
    
    def ensure_directories(self) -> None:
        """
        Create output directories if they don't exist.
        Called during application startup.
        """
        self.get_output_dir().mkdir(parents=True, exist_ok=True)
        self.get_videos_dir().mkdir(parents=True, exist_ok=True)
        self.get_tmp_dir().mkdir(parents=True, exist_ok=True)
    
    def get_log_level(self) -> str:
        """Get the appropriate log level based on DEBUG flag."""
        if self.DEBUG:
            return "DEBUG"
        return self.LOG_LEVEL


def get_settings() -> Settings:
    """
    Get a Settings instance.
    Settings are recreated on each call to ensure fresh configuration.
    
    Returns:
        Settings: The application settings instance
    """
    settings = Settings()
    settings.ensure_directories()
    return settings


# For testing and direct imports
settings = get_settings()
