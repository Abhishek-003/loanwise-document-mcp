from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.documents import router as document_router
from app.api.routes.health import router as health_router
from app.config import settings
from app.mcp.server import mcp
from app.queue.app import app as procrastinate_app

# Create MCP ASGI application
mcp_app = mcp.http_app(path="/")


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    async with (
        mcp_app.lifespan(application),
        procrastinate_app.open_async(),
    ):
        yield                                 # 3. app runs


# Create FastAPI application with MCP lifespan
app = FastAPI(
    title=settings.APP_NAME,
    lifespan=lifespan,
)

# REST API routes
app.include_router(health_router)
app.include_router(document_router)

# Mount MCP server
app.mount("/mcp", mcp_app)