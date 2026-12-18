
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.router import api_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app import models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Development convenience only.
    # Production schema management will use Alembic migrations.
    Base.metadata.create_all(bind=engine)

    yield

    engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI application reliability, telemetry, "
        "incident detection and investigation platform."
    ),
    lifespan=lifespan,
)


@app.get("/", tags=["System"])
def root():
    return {
        "message": "Welcome to AgentGuard AI",
        "version": settings.APP_VERSION,
        "status": "running",
    }


@app.get("/health", tags=["System"])
def health():
    return {
        "status": "healthy",
        "service": "agentguard-backend",
    }


@app.get("/health/ready", tags=["System"])
def readiness():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "database": "connected",
        }

    except SQLAlchemyError:
        return {
            "status": "not_ready",
            "database": "disconnected",
        }


app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX,
)
