"""
AI Security Lab - Configuration
==============================
Central configuration for all OWASP LLM Top 10 labs.
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Lab configuration settings."""

    # Groq API Configuration
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.6-27b")

    # Alternative models for specific labs
    FALLBACK_MODEL = "qwen/qwen3.6-27b"

    # Lab Settings
    MAX_TOKENS = 4096
    TEMPERATURE = 0.7

    # Safety Settings (for defense demonstrations)
    SAFETY_TEMPERATURE = 0.1

    @classmethod
    def validate(cls):
        """Validate that required configuration is present."""
        if not cls.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY not found!\n"
                "1. Copy .env.example to .env\n"
                "2. Add your Groq API key to .env"
            )
        return True
