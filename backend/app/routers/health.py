from fastapi import APIRouter
from app.services.neo4j_service import get_neo4j_service

router = APIRouter()


@router.get("/health")
async def health():
    neo4j = get_neo4j_service()
    return {
        "status": "ok",
        "neo4j_available": neo4j.available if neo4j else False,
    }
