from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import router
from .mcp.server import create_mcp_server
from .api.deps import init_ocr_service
from .core.config import settings
import uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Pre-load OCR service models
    init_ocr_service()
    yield


app = FastAPI(title="MCP OCR API", lifespan=lifespan)

# Add CORS Middleware to allow web clients (like MCP Inspector) to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

# Mount the MCP server to serve via SSE on /mcp
mcp_server = create_mcp_server()
app.mount("/mcp", mcp_server.sse_app())


def run_api():
    """Entry point for running the FastAPI server."""
    # Configurable host binding (0.0.0.0 exposes to local network)
    uvicorn.run(
        "mcp_ocr.main:app", 
        host=settings.host, 
        port=settings.port, 
        reload=True
    )  # nosec B104


def run_mcp():
    """Entry point for running the MCP server over stdio."""
    # Pre-load models for stdio as well
    init_ocr_service()
    mcp_server.run()
