from fastapi import Depends, Security, HTTPException
from fastapi.security import APIKeyHeader
from ..services.base import BaseOCRService
from ..services.rapid import RapidOCRService
from ..core.config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

_ocr_service: RapidOCRService | None = None


async def verify_api_key(api_key: str = Security(api_key_header)):
    """Verifies the API key if one is configured in the environment."""
    if settings.api_key and api_key != settings.api_key:
        raise HTTPException(status_code=403, detail="Invalid API Key")


def init_ocr_service():
    """Initialize the OCR service (useful for lifespan pre-loading)."""
    global _ocr_service
    if _ocr_service is None:
        _ocr_service = RapidOCRService()


def is_ocr_service_ready() -> bool:
    """Check if the OCR service has been initialized."""
    return _ocr_service is not None


async def get_ocr_service() -> BaseOCRService:
    """Async dependency to get the OCR service."""
    global _ocr_service
    if _ocr_service is None:
        _ocr_service = RapidOCRService()
    return _ocr_service
