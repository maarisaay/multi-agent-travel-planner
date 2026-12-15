import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Store application configuration settings.

    Attributes:
        google_api_key: API key used to authenticate with Google Gemini.
        gemini_model: Name of the Gemini model used by the application.
    """
    google_api_key: str = field(repr=False)
    gemini_model: str


def load_settings() -> Settings:
    """Load and validate application settings from environment variables.

    Returns:
        Settings: Validated application configuration.

    Raises:
        ValueError: If a required environment variable is missing or empty.
    """
    env_path = Path(__file__).resolve().parents[1] / ".env"
    load_dotenv(env_path)

    api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "").strip()

    if not api_key:
        raise ValueError("GOOGLE_API_KEY is not configured")

    if not model:
        raise ValueError("GEMINI_MODEL is not configured")

    return Settings(
        google_api_key=api_key,
        gemini_model=model,
    )