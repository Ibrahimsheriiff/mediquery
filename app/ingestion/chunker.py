from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from app.core.config import get_settings
import logging

logger = logging.getLogger(__name__)


def chunk_articles(articles: list[dict]) -> list[Document]:
    settings = get_settings()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    documents = []
    for article in articles:
        text = f"{article['title']}\n\n{article['abstract']}"
        chunks = splitter.split_text(text)

        for i, chunk in enumerate(chunks):
            doc = Document(
                page_content=chunk,
                metadata={
                    "title": article["title"],
                    "pmid": article.get("pmid", ""),
                    "year": article.get("year", ""),
                    "source": article.get("source", ""),
                    "chunk_index": i,
                },
            )
            documents.append(doc)

    logger.info(f"Created {len(documents)} chunks from {len(articles)} articles")
    return documents