import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.services.seed_loader import seed_loader
from app.services.fallback_service import fallback_service
from app.services.neo4j_service import init_neo4j_service
from app.routers import health, metadata, simulation, explanation, graph

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Loading seed data from %s", settings.DATA_DIR)
    seed_loader.load()
    fallback_service.load()
    logger.info("Seed data loaded successfully")

    neo4j = init_neo4j_service(settings.NEO4J_URI, settings.NEO4J_USER, settings.NEO4J_PASSWORD)
    neo4j_ok = await neo4j.connect()
    logger.info("Neo4j available: %s", neo4j_ok)

    yield
    # Shutdown
    await neo4j.close()


app = FastAPI(
    title="Le Rat Index 2026",
    description="Paris rat-encounter simulator — élections municipales 2026",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(metadata.router, prefix="/api")
app.include_router(simulation.router, prefix="/api")
app.include_router(explanation.router, prefix="/api")
app.include_router(graph.router, prefix="/api")
