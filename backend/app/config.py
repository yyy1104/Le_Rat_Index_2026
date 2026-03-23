from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path
import os


def _resolve_data_dir() -> Path:
    # Docker: data is at /app/data/processed
    docker_path = Path("/app/data/processed")
    if docker_path.exists():
        return docker_path
    # Local dev: relative to config.py
    return Path(__file__).parent.parent.parent / "data" / "processed"


class Settings(BaseSettings):
    NEO4J_URI: str = Field(default="bolt://localhost:7687", description="Neo4j Bolt URI")
    NEO4J_USER: str = Field(default="neo4j", description="Neo4j username")
    NEO4J_PASSWORD: str = Field(default="", description="Neo4j password")
    DATA_DIR: Path = Field(
        default_factory=_resolve_data_dir,
        description="Path to processed seed data",
    )
    BACKEND_CORS_ORIGINS: list[str] = Field(
        default=["http://localhost:5173", "http://localhost:3000"],
        description="Allowed CORS origins",
    )

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
