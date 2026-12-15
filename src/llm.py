from langchain_google_genai import ChatGoogleGenerativeAI

from src.config import Settings


def create_llm(settings: Settings) -> ChatGoogleGenerativeAI:
    """Initialize a Gemini language model with the provided settings.

    Args:
        settings: Application settings containing the API key and model name.

    Returns:
        ChatGoogleGenerativeAI: Configured Gemini language model instance.
    """
    return ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        api_key=settings.google_api_key,
        vertexai=False,
        timeout=30,
        max_retries=2,
    )