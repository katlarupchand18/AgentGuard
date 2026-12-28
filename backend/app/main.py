from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.agents import router as agents_router
from app.api.routes.executions import router as executions_router
from app.api.routes.health import router as health_router
from app.core.config import get_settings
from app.core.logging_config import configure_logging
from app.db import models  # noqa: F401
from app.db.database import Base, engine

settings = get_settings()
logger = configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("database_tables_initialized")
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

app.include_router(health_router)
app.include_router(executions_router)
app.include_router(agents_router)

logger.info("application_initialized")
