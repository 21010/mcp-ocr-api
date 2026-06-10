from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from ..models.schemas import HealthResponse, OCRResponse
from .deps import get_ocr_service
from ..services.base import BaseOCRService

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Endpoint for health checks."""
    return HealthResponse(status="ok")


@router.post("/api/v1/ocr", response_model=OCRResponse)
async def perform_ocr(
    file: UploadFile = File(...), service: BaseOCRService = Depends(get_ocr_service)
):
    """Endpoint to upload an image and get extracted text."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    # Enforce a 10MB limit to protect edge memory
    MAX_FILE_SIZE = 10 * 1024 * 1024

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")

    if not contents:
        raise HTTPException(status_code=400, detail="Empty file")

    text = await service.extract_text(contents)
    return OCRResponse(text=text)
