from pathlib import Path
import base64
from mcp.server.fastmcp import FastMCP
from ..api.deps import get_ocr_service


def create_mcp_server() -> FastMCP:
    """Create and configure the FastMCP server for OCR."""
    mcp = FastMCP("mcp-ocr")

    @mcp.tool()
    async def extract_text_from_base64(image_base64: str) -> str:
        """
        Extract text from a base64 encoded image.

        Args:
            image_base64: Base64 string of the image data.
        """
        try:
            image_data = base64.b64decode(image_base64)
            text = await get_ocr_service().extract_text(image_data)
            return text
        except Exception as e:
            return f"Error extracting text: {str(e)}"

    @mcp.tool()
    async def extract_text_from_file(file_path: str) -> str:
        """
        Extract text from a local image file. Much faster than base64 for local edge agents.

        Args:
            file_path: Absolute path to the local image file.
        """
        MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB limit
        ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}

        try:
            path = Path(file_path)
            if path.suffix.lower() not in ALLOWED_EXTENSIONS:
                return f"Error: Invalid file type '{path.suffix}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"

            if not path.exists():
                return f"Error: File '{file_path}' does not exist."

            if path.stat().st_size > MAX_FILE_SIZE:
                return "Error: File too large. Max size is 10MB."

            image_data = path.read_bytes()
            text = await get_ocr_service().extract_text(image_data)
            return text
        except Exception as e:
            return f"Error extracting text: {str(e)}"

    return mcp
