import pytest

from src.config import load_settings


def test_load_settings(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")

    settings = load_settings()

    assert settings.google_api_key == "test-key"
    assert settings.gemini_model == "test-model"


def test_missing_api_key(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")

    with pytest.raises(ValueError, match="GOOGLE_API_KEY"):
        load_settings()


def test_missing_model(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "")

    with pytest.raises(ValueError, match="GEMINI_MODEL"):
        load_settings()