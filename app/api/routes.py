from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import (
    QueryRequest, QueryResponse, SourceDocument,
    IngestRequest, StatsResponse,
)
from app.core.rag_chain import run_query
from app.core.vectorstore import get_collection_stats
from app.ingestion.pipeline import ingest_pubmed_query
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health")
async def health_check():
    return {"status": "ok", "service": "MediQuery API"}


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    try:
        stats = get_collection_stats()
        return StatsResponse(**stats)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query", response_model=QueryResponse)
async def query_knowledge_base(request: QueryRequest):
    try:
        result = run_query(request.question)
        sources = [SourceDocument(**s) for s in result["sources"]]
        return QueryResponse(
            answer=result["answer"],
            sources=sources,
            question=request.question,
        )
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest")
async def ingest(request: IngestRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(
        ingest_pubmed_query,
        request.query,
        request.max_results,
    )
    return {
        "status": "queued",
        "message": f"Ingestion started for: '{request.query}'",
    }