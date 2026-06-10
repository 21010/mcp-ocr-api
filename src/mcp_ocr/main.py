from fastapi import FastAPI
from .api.routes import router
from .mcp.server import create_mcp_server
import uvicorn

app = FastAPI(title="MCP OCR API")
app.include_router(router)

# Mount the MCP server to serve via SSE on /mcp
mcp_server = create_mcp_server()
app.mount("/mcp", mcp_server.sse_app())


def run_api():
    """Entry point for running the FastAPI server."""
    # Binding to 0.0.0.0 makes the server visible to all devices on your local network
    uvicorn.run("mcp_ocr.main:app", host="0.0.0.0", port=8000, reload=True)  # nosec B104


def run_mcp():
    """Entry point for running the MCP server over stdio."""
    mcp_server.run()
