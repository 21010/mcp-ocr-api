from ..services.base import BaseOCRService
from ..services.rapid import RapidOCRService

_ocr_service: RapidOCRService | None = None


def get_ocr_service() -> BaseOCRService:
    """FastAPI dependency to get the OCR service lazily."""
    global _ocr_service
    if _ocr_service is None:
        _ocr_service = RapidOCRService()
    return _ocr_service
