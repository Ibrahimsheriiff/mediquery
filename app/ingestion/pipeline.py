from app.ingestion.pubmed_fetcher import fetch_pubmed_abstracts
from app.ingestion.chunker import chunk_articles
from app.core.vectorstore import get_vectorstore
import logging

logger = logging.getLogger(__name__)


def ingest_pubmed_query(query: str, max_results: int = 10) -> dict:
    logger.info(f"Starting ingestion for: '{query}'")

    articles = fetch_pubmed_abstracts(query, max_results)
    if not articles:
        return {"status": "error", "message": "No articles found", "count": 0}

    documents = chunk_articles(articles)

    vectorstore = get_vectorstore()
    vectorstore.add_documents(documents)

    logger.info(f"Ingested {len(documents)} chunks")
    return {
        "status": "success",
        "articles_fetched": len(articles),
        "chunks_added": len(documents),
        "query": query,
    }