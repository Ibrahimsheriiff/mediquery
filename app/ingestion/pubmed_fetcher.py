from Bio import Entrez
from app.core.config import get_settings
import logging
import time

logger = logging.getLogger(__name__)


def fetch_pubmed_abstracts(query: str, max_results: int = 10) -> list[dict]:
    settings = get_settings()
    Entrez.email = settings.pubmed_email

    logger.info(f"Searching PubMed: '{query}'")

    # Step 1 — search for article IDs
    search_handle = Entrez.esearch(
        db="pubmed",
        term=query,
        retmax=max_results,
        sort="relevance",
    )
    search_results = Entrez.read(search_handle)
    search_handle.close()

    ids = search_results.get("IdList", [])
    if not ids:
        logger.warning(f"No results for: {query}")
        return []

    logger.info(f"Found {len(ids)} articles, fetching...")

    # Step 2 — fetch full records
    fetch_handle = Entrez.efetch(
        db="pubmed",
        id=",".join(ids),
        rettype="abstract",
        retmode="xml",
    )
    records = Entrez.read(fetch_handle)
    fetch_handle.close()

    # Step 3 — parse into clean dicts
    articles = []
    for record in records.get("PubmedArticle", []):
        try:
            article = record["MedlineCitation"]["Article"]
            pmid = str(record["MedlineCitation"]["PMID"])
            title = str(article.get("ArticleTitle", ""))

            abstract_texts = article.get("Abstract", {}).get("AbstractText", [])
            if isinstance(abstract_texts, list):
                abstract = " ".join(str(t) for t in abstract_texts)
            else:
                abstract = str(abstract_texts)

            if not abstract.strip():
                continue

            pub_date = article.get("Journal", {}).get("JournalIssue", {}).get("PubDate", {})
            year = str(pub_date.get("Year", ""))

            articles.append({
                "pmid": pmid,
                "title": title,
                "abstract": abstract,
                "year": year,
                "source": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                "query": query,
            })
        except Exception as e:
            logger.warning(f"Skipping article: {e}")
            continue

        time.sleep(0.34)  # NCBI rate limit: max 3 requests/sec

    logger.info(f"Fetched {len(articles)} abstracts")
    return articles