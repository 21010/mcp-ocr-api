from pathlib import Path
import base64
from mcp.server.fastmcp import FastMCP
from ..api.deps import get_ocr_service
from ..core.config import settings


def create_mcp_server() -> FastMCP:
    """Create and configure the FastMCP server for OCR."""
    mcp = FastMCP("mcp-ocr")

    @mcp.tool()
    async def extract_text_from_base64(image_base64: str) -> str:
        """
        Perform Optical Character Recognition (OCR) to extract text from a base64 encoded image or PDF string.
        Use this tool when the image/PDF is not available as a local file.
        Maximum supported image size is 10MB.

        Args:
            image_base64: The raw base64 encoded string of the image data.
        """
        try:
            # Strip data URI prefix if present (e.g., 'data:image/png;base64,...')
            if "base64," in image_base64:
                image_base64 = image_base64.split("base64,", 1)[1]

            # Approx 14MB base64 string ~ 10MB binary
            MAX_B64_LENGTH = int(settings.max_file_size * 1.4)
            if len(image_base64) > MAX_B64_LENGTH:
                return f"Error: Base64 string too large. Max size corresponds to ~{settings.max_file_size // (1024 * 1024)}MB image."

            image_data = base64.b64decode(image_base64)
            service = await get_ocr_service()
            text = await service.extract_text(image_data)
            return text
        except Exception as e:
            return f"Error extracting text: {str(e)}"

    @mcp.tool()
    async def extract_text_from_file(file_path: str) -> str:
        """
        Perform Optical Character Recognition (OCR) to extract text from a local image or PDF file.
        Prefer this tool over base64 extraction when you have a local file path, as it avoids memory limits and is faster.
        Supported formats: PNG, JPG, JPEG, TIFF, BMP, WEBP, PDF. Maximum file size: 10MB.

        Args:
            file_path: The absolute path to the local image/PDF file on the filesystem.
        """
        MAX_FILE_SIZE = settings.max_file_size
        ALLOWED_EXTENSIONS = {
            ".png",
            ".jpg",
            ".jpeg",
            ".tiff",
            ".tif",
            ".bmp",
            ".webp",
            ".pdf",
        }

        try:
            path = Path(file_path)
            if path.suffix.lower() not in ALLOWED_EXTENSIONS:
                return f"Error: Invalid file type '{path.suffix}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"

            if not path.exists():
                return f"Error: File '{file_path}' does not exist."

            if path.stat().st_size > MAX_FILE_SIZE:
                return f"Error: File too large. Max size is {settings.max_file_size // (1024 * 1024)}MB."

            image_data = path.read_bytes()
            service = await get_ocr_service()
            text = await service.extract_text(image_data)
            return text
        except Exception as e:
            return f"Error extracting text: {str(e)}"

    return mcp
