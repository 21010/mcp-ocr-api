from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from ..models.schemas import HealthResponse, OCRResponse
from .deps import get_ocr_service, verify_api_key, is_ocr_service_ready
from ..services.base import BaseOCRService
from ..core.config import settings
from ..core.logger import setup_logger
import time

router = APIRouter()
logger = setup_logger("mcp_ocr.api")


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Deep health probe to verify system readiness."""
    if not is_ocr_service_ready():
        logger.error("Health check failed: OCR service not initialized")
        raise HTTPException(status_code=503, detail="OCR Service not initialized")
    return HealthResponse(status="ok")


@router.post(
    "/api/v1/ocr", response_model=OCRResponse, dependencies=[Depends(verify_api_key)]
)
async def perform_ocr(
    file: UploadFile = File(...), service: BaseOCRService = Depends(get_ocr_service)
):
    """Endpoint to upload an image and get extracted text."""
    # Allow images, PDFs, and generic binary streams (often used by clients for .tif files)
    allowed_types = ["application/pdf", "application/octet-stream"]
    if file.content_type and not (
        file.content_type.startswith("image/") or file.content_type in allowed_types
    ):
        raise HTTPException(
            status_code=400, detail="File must be an image, PDF, or octet-stream"
        )

    # Enforce a size limit to protect edge memory
    MAX_FILE_SIZE = settings.max_file_size

    # Read up to MAX_FILE_SIZE + 1 bytes. If we get more than MAX_FILE_SIZE, it's too big.
    file_bytes = await file.read(MAX_FILE_SIZE + 1)
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large (max {settings.max_file_size // (1024 * 1024)}MB)",
        )

    if not file_bytes:
        raise HTTPException(status_code=400, detail="Empty file")

    try:
        start_time = time.time()
        logger.info(
            "Received OCR upload",
            extra={
                "extra_info": {
                    "filename": file.filename,
                    "content_type": file.content_type,
                    "size_bytes": len(file_bytes),
                }
            },
        )

        text = await service.extract_text(file_bytes)

        elapsed = time.time() - start_time
        logger.info(
            "OCR completed successfully",
            extra={
                "extra_info": {
                    "elapsed_ms": round(elapsed * 1000, 2),
                    "text_length": len(text),
                }
            },
        )

        return OCRResponse(text=text)
    except Exception as e:
        logger.error(f"OCR processing failed: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during OCR")
