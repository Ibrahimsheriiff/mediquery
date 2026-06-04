from langchain_huggingface import HuggingFaceEmbeddings
from app.core.config import get_settings
from functools import lru_cache
import logging

logger = logging.getLogger(__name__)


@lru_cache()
def get_embeddings() -> HuggingFaceEmbeddings:
    settings = get_settings()
    logger.info(f"Loading BioBERT: {settings.embedding_model}")

    embeddings = HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    return embeddings