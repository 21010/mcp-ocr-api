import azure.functions as func
from mcp_ocr.main import app as fastapi_app

# The AsgiFunctionApp allows running an ASGI app (like FastAPI) directly
app = func.AsgiFunctionApp(app=fastapi_app, http_auth_level=func.AuthLevel.ANONYMOUS)
