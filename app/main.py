
from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.config import settings
from app.mcp.server import mcp

app = FastAPI(title=settings.APP_NAME)

# REST API routes
app.include_router(health_router)

# Remote MCP endpoint
app.mount("/mcp", mcp.http_app())
