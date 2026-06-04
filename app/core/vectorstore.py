from langchain_chroma import Chroma
from app.core.config import get_settings
from app.core.embeddings import get_embeddings
from functools import lru_cache
import chromadb
import logging

logger = logging.getLogger(__name__)


@lru_cache()
def get_vectorstore() -> Chroma:
    settings = get_settings()
    logger.info(f"Connecting to ChromaDB at: {settings.chroma_persist_dir}")

    client = chromadb.PersistentClient(path=settings.chroma_persist_dir)

    vectorstore = Chroma(
        client=client,
        collection_name=settings.collection_name,
        embedding_function=get_embeddings(),
    )
    return vectorstore


def get_retriever():
    settings = get_settings()
    vectorstore = get_vectorstore()
    return vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": settings.retrieval_k,
            "fetch_k": settings.retrieval_k * 3,
        },
    )


def get_collection_stats() -> dict:
    vectorstore = get_vectorstore()
    count = vectorstore._collection.count()
    return {"document_count": count}