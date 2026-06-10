from mcp.server.fastmcp import FastMCP
from fastapi import FastAPI

mcp = FastMCP("test")
app = FastAPI()

app.mount("/mcp", mcp.sse_app())
print("Mounting successful!")
