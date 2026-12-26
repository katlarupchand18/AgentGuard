from fastapi import FastAPI

from app.api.routes.health import router as health_router

app = FastAPI(
    title="AgentGuard API",
    description="AI Agent Reliability and Observability Platform",
    version="0.1.0",
)

app.include_router(health_router)
