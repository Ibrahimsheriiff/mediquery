from pydantic_settings import BaseSettings
from functools import lru_cache
from pydantic import ConfigDict


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env")

    chroma_persist_dir: str = "./data/chroma"
    embedding_model: str = "dmis-lab/biobert-base-cased-v1.2"
    hf_token: str = ""
    pubmed_email: str = "mediquery@example.com"
    cors_origins: str = "http://localhost:5173"

    chunk_size: int = 512
    chunk_overlap: int = 64
    retrieval_k: int = 5
    collection_name: str = "medical_docs"


@lru_cache()
def get_settings() -> Settings:
    return Settings()