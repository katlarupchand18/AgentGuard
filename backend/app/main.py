
from fastapi import FastAPI

from app.api.routes.executions import router as executions_router
from app.api.routes.health import router as health_router
from app.core.config import get_settings
from app.core.logging_config import configure_logging

settings = get_settings()
logger = configure_logging()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

app.include_router(health_router)
app.include_router(executions_router)

logger.info("application_initialized")
