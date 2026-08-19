"""
Embedding Service — generates text embeddings using Google Generative AI.
Used by the RAG service for vector similarity search.
Gracefully degrades if the API is unavailable.
"""

from typing import Optional
from config import get_settings


def generate_embedding(text: str) -> Optional[list[float]]:
    """
    Generate an embedding vector for the given text.
    Returns None if the Gemini API is unavailable or fails.
    """
    settings = get_settings()

    if not settings.gemini_configured:
        return None

    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)

        result = genai.embed_content(
            model=f"models/{settings.EMBEDDING_MODEL}",
            content=text,
            task_type="retrieval_document",
        )

        return result["embedding"]
    except Exception as e:
        print(f"⚠ Embedding generation failed: {e}")
        return None


def generate_query_embedding(text: str) -> Optional[list[float]]:
    """
    Generate an embedding for a search query.
    Uses 'retrieval_query' task type for better search performance.
    """
    settings = get_settings()

    if not settings.gemini_configured:
        return None

    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)

        result = genai.embed_content(
            model=f"models/{settings.EMBEDDING_MODEL}",
            content=text,
            task_type="retrieval_query",
        )

        return result["embedding"]
    except Exception as e:
        print(f"⚠ Query embedding generation failed: {e}")
        return None


def generate_embeddings_batch(texts: list[str]) -> list[Optional[list[float]]]:
    """
    Generate embeddings for multiple texts.
    Returns a list of embeddings (None for any that fail).
    """
    settings = get_settings()

    if not settings.gemini_configured:
        return [None] * len(texts)

    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)

        results = []
        # Process in batches of 100 (API limit)
        for i in range(0, len(texts), 100):
            batch = texts[i:i + 100]
            for text in batch:
                try:
                    result = genai.embed_content(
                        model=f"models/{settings.EMBEDDING_MODEL}",
                        content=text,
                        task_type="retrieval_document",
                    )
                    results.append(result["embedding"])
                except Exception:
                    results.append(None)

        return results
    except Exception as e:
        print(f"⚠ Batch embedding failed: {e}")
        return [None] * len(texts)
